(async function () {
  const get = id => document.getElementById(id);
  const data = window.atlasBundle || await Promise.all(["./data/atlas_fields.json", "./vendor/world-cn-standard.json","./data/atlas_iso.json"].map(async url => {
    const r = await fetch(url);
    if (!r.ok) throw Error(url);
    return r.json();
  }));
  const [fields, world, codes] = data;
  const countries = new Intl.DisplayNames("zh-CN", {type:"region"});
  const country = code => countries.of(code);
  const fmt = n => n.toLocaleString("zh-CN");
  const bounds = [1,10,100,1000,10000];
  const palette = ["#cdd4cb","#cae5d9","#94cfb9","#57af96","#26816f","#105446"];
  const color = n => palette[d3.bisectRight(bounds,n || 0)];
  const labels = ["未返回","1–9","10–99","100–999","1,000–9,999","≥10,000 篇"];
  labels.forEach((label,i) => {
    const span = document.createElement("span");
    span.innerHTML = '<i class="chip"></i>';
    span.firstChild.style.background = palette[i];
    span.append(label);
    get("key").append(span);
  });
  const svg = d3.select("svg");
  const features = world.features.filter(f => f.properties.name !== "Antarctica");
  const proj = d3.geoNaturalEarth1().fitExtent([[4,6],[896,429]],{type:"FeatureCollection",features});
  const path = d3.geoPath(proj);
  svg.append("path").attr("d",path(d3.geoGraticule10())).attr("fill","none").attr("stroke","#ccd6cf").attr("stroke-width",0.5);
  const paths = svg.selectAll(".country").data(features).join("path").attr("class","country").attr("d",path).attr("stroke","#f8fbf4").attr("stroke-width",0.55);
  svg.selectAll(".dash").data(world.nine_dash || []).join("path").attr("d",path).attr("fill","none").attr("stroke","#677b72").attr("stroke-width",0.7).attr("pointer-events","none");
  const codeOf = f => codes[String(f.id).padStart(3,"0")];
  let current;
  function choose(cc) {
    paths.classed("work-region", false);
    get("clear").hidden = true;
    const n = current.countries[cc];
    get("info").textContent = cc ? country(cc) + "　" + (n ? fmt(n) + " 篇" : "本次分组未返回记录") : "选择地图或列表中的国家与地区，查看篇数";
    paths.classed("active", f => !!cc && codeOf(f) === cc);
    document.querySelectorAll(".row").forEach(el => el.classList.toggle("on",el.dataset.cc===cc));
  }
  paths.on("click", (_,f) => choose(codeOf(f)));
  paths.append("title");
  function options(id, values, value) {
    get(id).replaceChildren(...values.map(([k,v]) => new Option(v,k)));
    get(id).value = value;
  }
  const unique = values => Array.from(new Set(values)).map(v=>[v,v]);
  function render() {
    current = fields.find(f=>f.id===location.hash.slice(1)) || fields[0];
    const {id,name,cluster,group,terms,source,examples} = current;
    options("cluster",unique(fields.map(f=>f.cluster)),cluster);
    options("group",unique(fields.filter(f=>f.cluster===cluster).map(f=>f.group)),group);
    options("field",fields.filter(f=>f.group===group).map(f=>[f.id,f.id+"　"+f.name]),id);
    get("case").hidden = id !== "093";
    get("name").textContent=name;
    get("crumb").textContent=cluster+"　／　"+group;
    get("page").textContent=id+" / "+fields.length;
    get("prev").disabled=current===fields[0];
    get("next").disabled=current===fields.at(-1);
    paths.attr("fill",f=>color(current.countries[codeOf(f)]));
    paths.select("title").text(f=>{const cc=codeOf(f);return (cc?country(cc):f.properties.name)+" · "+(current.countries[cc]?fmt(current.countries[cc])+" 篇":"未返回")});
    const entries=Object.entries(current.countries).sort((a,b)=>b[1]-a[1]);
    get("rank").textContent=entries.length+" 个国家与地区";
    get("list").replaceChildren(...entries.map(([cc,n])=>{
      const b=document.createElement("button");
      b.className="row"; b.dataset.cc=cc;
      b.style.setProperty("--bar",(100*n/entries[0][1])+"%");
      b.append(country(cc),Object.assign(document.createElement("b"),{textContent:fmt(n)}));
      b.onclick=()=>choose(cc);
      return b;
    }));
    get("list").scrollTop=0;
    choose(null);
    get("terms").textContent=terms.split("|").join("　／　");
    get("source").href=source;
    get("works").replaceChildren(...(examples || []).map(w=>{
      const li=document.createElement("li");
      const a=Object.assign(document.createElement("a"),{href:w.url,target:"_blank",rel:"noopener",textContent:w.title});
      li.append(a,Object.assign(document.createElement("small"),{textContent:[w.year,w.author,w.codes.length ? w.codes.map(country).join("、") : "机构地区缺失"].filter(Boolean).join(" · ")}));
      if(w.codes.length){
        const button=document.createElement("button");
        button.className="locate";
        button.textContent="定位署名地区";
        button.onclick=()=>{
          choose(null);
          paths.classed("work-region",f=>w.codes.includes(codeOf(f)));
          get("info").textContent=w.year+" · "+w.title+"　／　"+w.codes.map(country).join("、");
          get("clear").hidden=false;
          document.querySelector(".plate").scrollIntoView({block:"center"});
        };
        li.append(button);
      }
      return li;
    }));
  }
  function move(n){const f=fields[fields.indexOf(current)+n];if(f)location.hash=f.id}
  for(const k of ["cluster","group"])get(k).onchange=e=>location.hash=fields.find(f=>f[k]===e.target.value).id;
  get("field").onchange=e=>location.hash=e.target.value;
  get("prev").onclick=()=>move(-1);
  get("next").onclick=()=>move(1);
  document.addEventListener("keydown",e=>{if(e.target.matches("select,input"))return;if(e.key==="ArrowRight")move(1);if(e.key==="ArrowLeft")move(-1)});
  get("clear").onclick=()=>choose(null);
  addEventListener("hashchange",render);
  render();
})().catch(e=>{document.getElementById("name").textContent="地图数据加载失败";console.error(e)});
