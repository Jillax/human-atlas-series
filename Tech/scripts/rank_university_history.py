"""Rank universities from dated, school-linked historical evidence and the recent comparison."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from pathlib import Path
import re

from fetch_university_history import ERAS, jobs
from fetch_history_venues import REQUIRE_TITLE, jobs as venue_jobs
from frontier_ranking import UNIVERSITY_SYSTEM_IDS
from history_university_inputs import CUTOFF, FRONTIER, OUT, ROOT, read, save, scopes
from institution_composite import title_matches
from rank_frontier_release import RESEARCH_ONLY, exclusion_reason
from refine_quant_institutions import CC_ZH
from report_frontier_all import labels

RELEASE = ROOT/"scripts/cache_rankings/history_top8_all72.json"
ERA_WEIGHTS = (.25,.25,.30,.20)
HISTORY_SHARE = .90
REGISTRY = OUT/"ror_v2.16.json"


class Identities:
    def __init__(self):
        self.registry = read(REGISTRY)
        self.mag = {}
        self.names = {}
        self.recent = defaultdict(dict)
        with (FRONTIER/"高校定榜_逐校与分项.csv").open(encoding="utf-8-sig",newline="") as data:
            for row in csv.DictReader(data):
                iid, ror = row["OpenAlex ID"], row["ROR"]
                if not ror:
                    continue
                self.mag[iid] = ror
                if row["中文名"]:
                    self.names[ror] = (row["英文名"],row["中文名"])
                if row["核验名次"]:
                    self.recent[row["领域"]][ror] = float(row["综合分"])
        self.blocked = {self.mag[i] for i in UNIVERSITY_SYSTEM_IDS | RESEARCH_ONLY if i in self.mag}
        self.overrides = read(ROOT/"scripts/history_names.json")

    @lru_cache(maxsize=None)
    def canonical(self, ror):
        seen = set()
        while ror in self.registry and ror not in self.blocked and ror not in seen:
            seen.add(ror)
            info = self.registry[ror]
            if ("university system" in info["name"].lower() or info["name"].lower().endswith(" system")
                    or info["name"] in ("University of London","University of California, Office of the President")):
                return None
            if info["status"] == "active":
                return ror
            successors = info["successors"]
            if len(successors) != 1 or self.registry.get(successors[0],{}).get("cc") != info["cc"]:
                return None
            ror = successors[0]
        return None

    def slots(self, orgs):
        slots = set()
        for org, _, rors, mags in orgs:
            ids = set(rors) if rors else {self.mag["I"+m] for m in mags if "I"+m in self.mag}
            mapped = {self.canonical(i) for i in ids}
            school = next(iter(mapped)) if len(mapped)==1 else None
            slots.add(school or org)
        return slots

    def label(self, ror):
        info = self.registry[ror]
        en, zh = self.names.get(ror, labels(info["name"]))
        zh = zh or info["zh"]
        if ror in self.overrides:
            en,zh = self.overrides[ror]
        return en,zh


def scaled(values):
    peak = max(values.values(),default=0)
    return {k:100*(v/peak)**.65 for k,v in values.items() if v>0} if peak else {}


def mix(components):
    result = Counter()
    weight = sum(w for w, scores in components if scores)
    for w,scores in components:
        for key, val in scores.items():
            result[key] += w*val/weight
    return result


def compile_field(slug, field, inputs, identity, venues=()):
    papers = {}
    samples = defaultdict(set)
    def include(record,branch,era,order):
        oid,doi,title,date,cites,orgs = record
        if not title or not date or not ERAS[era][0] <= date[:10] <= ERAS[era][1]:
            return
        if exclusion_reason({"title":title,"doi":doi}):
            return
        key = doi or oid
        slots = identity.slots(orgs)
        if key not in papers:
            papers[key] = {"key":key,"id":oid,"doi":doi,"title":title,"date":date[:10],
                           "slots":slots,"citations":cites or 0}
        else:
            paper = papers[key]
            paper["slots"].update(slots)
            paper["date"] = min(date[:10],paper["date"])
        samples[branch,era,order].add(key)
    terms = defaultdict(set)
    for path,scope,order,term,branch,era in inputs:
        source = read(path)
        if source["filter"] != scope or source["sort"] != order:
            raise ValueError(f"Wrong snapshot: {path}")
        terms[branch].add(term)
        for record in source["works"]:
            if record[2] and title_matches(record[2],term,slug):
                include(record,branch,era,order)
    for _,branch,era,issn,path in venues:
        source = read(path)
        if source["issn"] != issn:
            raise ValueError(f"Wrong journal: {path}")
        for record in source["works"]:
            if slug not in REQUIRE_TITLE or any(title_matches(record[2] or "",t,slug) for t in terms[branch]):
                include(record,branch,era,"venue")
    evidence = defaultdict(set)
    for key,paper in papers.items():
        for school in paper["slots"]:
            if school in identity.registry:
                evidence[school].add(key)
    def earliest(key):
        return papers[key]["date"]
    years = {r:{earliest(k)[:4] for k in keys} for r,keys in evidence.items()}
    eligible = {r for r,keys in evidence.items() if len(keys)>=8 and len(years[r])>=3}
    era_scores = []
    coverage = []
    for era,(start,end) in enumerate(ERAS):
        branches = []
        counts = []
        for branch in range(len(field)):
            metrics = []
            observed = set()
            for order,w in (("relevance",.35),("citations",.45),("venue",.20)):
                mass = Counter()
                occ = Counter()
                for key in samples[branch,era,order]:
                    p = papers[key]
                    if not start <= p["date"] <= end or (order=="citations" and not p["citations"]):
                        continue
                    slots = p["slots"]
                    for ror in slots:
                        if ror in identity.registry:
                            observed.add(key)
                            mass[ror] += 1/len(slots)
                            occ[ror] += 1
                metrics.append((w,scaled({k:v*occ[k]/(occ[k]+3) for k,v in mass.items()})))
            if len(observed) >= 8:
                branches.append((1,mix(metrics)))
            counts.append(len(observed))
        coverage.append(counts)
        era_scores.append(mix(branches))
    def era_support(i):
        return sum(min(n/50,1) if n>=8 else 0 for n in coverage[i])/len(coverage[i])
    recent_obs = mix([(6*era_support(3),era_scores[3]),(era_support(4),era_scores[4])])
    broad = era_scores[:3] + [recent_obs]
    support = [era_support(i) for i in range(3)]+[(6*era_support(3)+era_support(4))/7]
    recent_model = scaled(identity.recent[field_name(slug)])
    def calculate(weights,history_share):
        hist = mix([(w*s,values) for w,s,values in zip(weights,support,broad) if w*s>0])
        return mix([(history_share,hist),(1-history_share,recent_model)])
    scores = calculate(ERA_WEIGHTS,HISTORY_SHARE)
    variants = [calculate((.35,.30,.20,.15),.95),calculate((.20,.20,.30,.30),.85),
                calculate(ERA_WEIGHTS,1)]
    def ordering(s):
        return sorted(eligible,key=lambda r:(-s.get(r,0),-len(evidence[r]),r))
    ranked = ordering(scores)
    if len(ranked)<8: raise ValueError(f"{slug}: only {len(ranked)} eligible schools")
    alternates = [{r:n for n,r in enumerate(ordering(s),1)} for s in variants]
    rows = []
    for rank,ror in enumerate(ranked,1):
        info = identity.registry[ror]
        en,zh = identity.label(ror)
        cc = info["cc"]
        region = "中国台湾" if cc=="TW" else CC_ZH.get(cc,cc)
        name = " ".join([en,zh]).strip()
        label = "中国台湾 · "+name if cc=="TW" else f"{name} ({region})"
        keys = evidence[ror]
        dates = sorted(years[ror])
        row = {"rank":rank,"key":ror,"ror":ror,"en":en,"zh":zh,"name":info["name"],"country":cc,
               "region":region,"label":label,"score":scores.get(ror,0),"papers":len(keys),"years":dates,
               "era_scores":[a.get(ror,0) for a in broad],"recent_component":recent_model.get(ror,0),
               "variant_ranks":[a[ror] for a in alternates]}
        if rank<=8:
            by_date = sorted(keys,key=lambda k:(earliest(k),k))
            selected = list(dict.fromkeys([by_date[0],max(by_date,key=lambda k:papers[k]["citations"]),by_date[-1]]))
            row["proof"] = [{k:v for k,v in papers[key].items() if k!="slots"} for key in selected]
            row["seat_works"] = sorted(keys)
        rows.append(row)
    return {"slug":slug,"name":field_name(slug),"branches":[b[0] for b in field],"periods":ERAS,
            "eligible":len(ranked),"coverage":coverage,"era_support":support,
            "matched":len(papers),"linked":len(set.union(set(),*evidence.values())),
            "last_2026":max((p["date"] for p in papers.values() if p["date"].startswith("2026")),default=None),
            "top8":rows[:8],"rows":rows}


@lru_cache(maxsize=1)
def config():
    return read(FRONTIER/"collection_config.json")


def field_name(slug):
    return config()[slug]["name"]


def main():
    import argparse
    args = argparse.ArgumentParser()
    args.add_argument("--trial",action="store_true")
    trial = args.parse_args().trial
    identity = Identities()
    all_jobs = defaultdict(list)
    for job in jobs():
        all_jobs[job[0].parent.name].append(job)
    venues = defaultdict(list)
    for job in venue_jobs(): venues[job[0]].append(job)
    results = {}
    full = []
    for slug, branches in scopes().items():
        if trial and not all(job[0].exists() for job in all_jobs[slug]):
            continue
        item = compile_field(slug,branches,all_jobs[slug],identity,
                             [v for v in venues[slug] if v[-1].exists()] if trial else venues[slug])
        full.extend((slug,r) for r in item.pop("rows"))
        results[slug] = item
    if trial:
        save(OUT/"trial.json",results)
        print("Trial fields",len(results))
        return
    if len(results)!=72: raise ValueError("Incomplete release")
    save(OUT/"historical_results.json",results)
    with (OUT/"高校历史榜_全候选.csv").open("w",encoding="utf-8-sig",newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["领域","名次","大学","ROR","综合分","去重样本篇数","最早样本年","最晚样本年","1950–1979","1980–1999","2000–2019","2020–2026","近五年分项"])
        for slug,r in full:
            writer.writerow([field_name(slug),r["rank"],r["name"],r["ror"],round(r["score"],6),r["papers"],
                             r["years"][0],r["years"][-1],*[round(x,6) for x in r["era_scores"]],round(r["recent_component"],6)])
    compact = {s:{**f,"top8":[{k:v for k,v in row.items() if k!="seat_works"} for row in f["top8"]]} for s,f in results.items()}
    missing = {r["ror"]:r["name"] for f in results.values() for r in f["top8"] if not r["zh"]}
    if missing:
        save(OUT/"names_needed.json",missing)
        raise ValueError(f"{len(missing)} missing Chinese display names")
    save(RELEASE,compact)
    print("Ranked",len(results),"fields,",len(full),"eligible university-field combinations")


if __name__ == "__main__":
    main()
