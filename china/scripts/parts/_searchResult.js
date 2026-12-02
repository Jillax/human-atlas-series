function showResult(url, requestData) {

    hideInfo();

    $.post(url, requestData, function (data) {

        if (stringNotEmpty(data.ResponseResult)) {
            console.log(data.ResponseResult);
        }

        if (stringNotEmpty(data.searchResultAll) && data.searchResultAll.status == 1000) {
            hideInfo();
            pageData = data;
            searchResultAll = data.searchResultAll;
            //参数赋值
            if (stringNotEmpty(data.searchBoxSettings)) {
                rangeSelections = data.searchBoxSettings.rangeSelections;
            }
            if (stringNotEmpty(searchResultAll.searchCondition.column)) {
                column2 = replaces(searchResultAll.searchCondition.column);
            }
            siteAddress = data.siteAddress;
            allSearchWord = replaces(data.allSearchWord);
            noSearchWordBefore = data.noSearchWord;
            orSearchTypeBefore = data.orSearchType;
            pageNum = searchResultAll.searchCondition.pageNum;
            intervalSeconds = data.intervalSeconds;
            lastVisitTime = data.lastVisitTime
            if (stringNotEmpty(intervalSeconds)) {
                time = parseInt(intervalSeconds) + 1;
            }
            sonSiteCode = data.sonSiteCode;
            areaSearch = data.areaSearch;
            zffwTotal = searchResultAll.total;
            if (stringNotEmpty(searchResultAll.total)) {
                resultCount = searchResultAll.total;
            } else {
                resultCount = 0;
            }
            $("#pageNum").val(0)
            $("#times").text(data.time);
            $("#manualWord").val(data.manualWord);
            $("#originWordPlace").val(data.originWordPlace);
            $("#areaSearchFlag").val(data.areaSearchFlag);
            $("#sonSiteCode").val(sonSiteCode)
            $("#startTime").val(data.startTime);
            $("#endTime").val(data.endTime);
            $("#timeStamp").val(data.timeStamp);
            $("#searchLogId").val(data.searchLogId);
            $("#wordPlace").val(searchResultAll.searchCondition.wordPlace);
            $("#orderBy").val(searchResultAll.searchCondition.orderBy);
            $("#fileType").val(data.fileType);
            if (stringNotEmpty(data.left_right_index)) {
                left_right_index = data.left_right_index
            }
            $("#left_right_index").val(left_right_index);
            $("#label").val(data.labelCondition);
            $("#searchStamp").val(data.searchType);
            $("#checkHandleTemp").val(data.checkHandle);
            $("#secondSearchWords").val(data.searchWords);
            //实际页码是从0开始
            let turnToPageValue = parseInt(searchResultAll.searchCondition.pageNum) + 1;
            $("#turnToPageValue").val(turnToPageValue);
            //仅扬州显示跳转按钮
            if (resultCount != 0) {
                if (siteCode == '3210000002') {
                    $("#jumpTopageUl").css("visibility", "visible");
                    $(".pagination").css("margin-left", "-135px");
                }
                //马鞍山站点增加首页跳转功能
                if (siteCode == '3405000046') {
                    $("#jumpTopageUl").css("visibility", "visible");
                    $("#jumpToFirstUl").css("visibility", "visible");
                    $(".pagination").css("margin-left", "-120px");
                }
            } else {
                $("#jumpTopageUl").css("visibility", "hidden");
                $("#jumpToFirstUl").css("visibility", "hidden");
            }


            //选择栏目
            column = data.column;
            if ($("#showTitle .on a").length == 0 || !$("#showTitle .on a").attr("id") == column) {
                $("#showTitle li ").removeClass("on");
                $("#showTitle li a").each(function () {
                    if ($(this).attr("id") == column) {
                        $(this).parent().addClass("on");
                        return;
                    }
                });
            }
            //热搜词
            if (webConfig.indexOf("热搜词") > -1) {
                $("#hotWord ul").remove();
                for (var i = 0; i < data.hotWords.length; i++) {
                    var hotWord = data.hotWords[i];
                    var ul = " <ul class=\"fl\">\n" +
                        "                                            <li><a href=\"javascript:void(0);\" onclick=\"searchProcess(this.id, 12)\"\n" +
                        "                                                   id=" + hotWord + ">" + hotWord + "</a></li>\n" +
                        "                                        </ul>"
                    $("#hotWord").append(ul)
                }
            }

            //热搜词根据站点设置样式：
            if (siteCode == 'N000026543') {
                $(".hotWord h1").css("color", "white");
                $(".hotWord ul li a").css("color", "white");
            } else {
                $(".hotWord h1").css("color", "#8c8c8c");
                $(".hotWord ul li a").css("color", "#8c8c8c");
            }

            //索引栏目
            type = data.type;
            //结果条数
            if ((type != '图片' && type != '视频') || (type == '图片' && (stringNotEmpty(searchResultAll.searchTotal) || stringNotEmpty(searchResultAll.Images)) || (type == '视频' && stringNotEmpty(searchResultAll.searchTotal)))) {
                if (stringNotEmpty(searchResultAll.total)) {
                    $("#resultTotal").html(conditionArrayResult[14] + "<span>" + searchResultAll.total + "</span>" + " " + conditionArrayResult[15])
                } else {
                    $("#resultTotal").html(conditionArrayResult[14] + "<span>0</span>" + " " + conditionArrayResult[15])
                }
            }


            //文号搜索条件
            if (data.wordPlaceStamp == 1) {
                $(".searcRresultSort .wordPlace").eq(0).removeClass("icon-radioS").addClass("icon-radioD");
                $(".searcRresultSort .wordPlace").eq(1).removeClass("icon-radioD").addClass("icon-radioS");
            } else {
                $(".searcRresultSort .wordPlace").eq(1).removeClass("icon-radioS").addClass("icon-radioD");
                $(".searcRresultSort .wordPlace").eq(0).removeClass("icon-radioD").addClass("icon-radioS");
            }
            if (data.orderByStamp == 1) {
                $(".searcRresultSort .OrderByHigh").eq(0).removeClass("icon-radioS").addClass("icon-radioD");
                $(".searcRresultSort .OrderByHigh").eq(1).removeClass("icon-radioD").addClass("icon-radioS");
            } else {
                $(".searcRresultSort .OrderByHigh").eq(1).removeClass("icon-radioS").addClass("icon-radioD");
                $(".searcRresultSort .OrderByHigh").eq(0).removeClass("icon-radioD").addClass("icon-radioS");
            }
            //文号搜索 主题分类和发文机构下拉
            if (webConfig.indexOf("文号搜索") > -1) {
                $(".dropDownTopical ul").empty();
                $(".dropDownDocName ul").empty();

                $(".dropDownTopical ul").append(' <li><a href="javascript:;">全部</a></li>')
                $(".dropDownDocName ul").append(' <li><a href="javascript:;">所有机构</a></li>')
                if (stringNotEmpty(data.docTypeList) && stringNotEmpty(data.docTypeList.data)) {
                    for (var i = 0; i < data.docTypeList.data.length; i++) {
                        var docType = data.docTypeList.data[i]
                        if (stringNotEmpty(docType.key) && docType.key != "null") {
                            $(".dropDownTopical ul").append('<li><a href="javascript:;">' + docType.key + '</a></li>')
                        }
                    }
                }
                if (stringNotEmpty(data.organizationTypeList) && stringNotEmpty(data.organizationTypeList.data)) {
                    for (var i = 0; i < data.organizationTypeList.data.length; i++) {
                        var organizationType = data.organizationTypeList.data[i]
                        if (stringNotEmpty(organizationType.key) && organizationType.key != "null") {
                            $(".dropDownDocName ul").append('<li><a href="javascript:;">' + organizationType.key + '</a></li>')
                        }
                    }
                }


            }


            //搜索词处理
            var searchWord = "";
            if (stringNotEmpty(allSearchWord)) {
                searchWord = allSearchWord;
            } else if (stringNotEmpty(data.docType) || stringNotEmpty(data.docYear) || stringNotEmpty(data.docNo)) {
                if (stringNotEmpty(data.docType)) {
                    searchWord += data.docType;
                }
                if (stringNotEmpty(data.docYear)) {
                    searchWord += '〔' + data.docYear + '〕';
                }
                if (stringNotEmpty(data.docNo)) {
                    searchWord += data.docNo + '号';
                }
            } else if (stringNotEmpty(data.indexno)) {
                searchWord = data.indexno;
            } else if (stringNotEmpty(data.appendixName)) {
                searchWord = data.appendixName;
            } else if (stringNotEmpty(data.topical)) {
                searchWord = data.topical;
            } else if (stringNotEmpty(data.docName)) {
                searchWord = data.docName;
            } else if (stringNotEmpty(data.appendixContent)) {
                searchWord = data.appendixContent;
            }

            $("#allSearchWord").val(searchWord);
            $("#allSearchWor").val(searchWord);


            // 默认/全文匹配/标题匹配
            var wordPlace = $("#wordPlace").val();
            var wordPlaceText = "";
            if (language == 2) {
                //英文
                if (wordPlace == '0') {
                    wordPlaceText = "full text";
                } else if (wordPlace == '1') {
                    wordPlaceText = "title";
                }
            } else {
                if (wordPlace == '0') {
                    wordPlaceText = "全文匹配";
                } else if (wordPlace == '1') {
                    wordPlaceText = "标题匹配";
                }
            }
            $("#selectRange").text(wordPlaceText);
            $('#selectRangeValue').val(wordPlace)

            if (data.status == 1011) {
                // 2021-0802 取消
                //$(".searchForbid").css("display","block");
                $("#fullSiteSpan").text(allSearchWord);
                $(".searchNotResults").css("display", "block");

                //判断是否有自定义提示内容
                if (stringNotEmpty(searchStyle.noFoundTips)) {
                    //清空原有内容
                    $("#listTips").html("")
                    //填充自定义内容
                    $("#listTips").html(searchStyle.noFoundTips)
                }

                //console.log("当前搜索词："+searchWord+"是违禁词！");
                return;
            }
            //苏州我要查
            if (column == '我要查' && stringNotEmpty(data.boxUrl)) {
                if (searchStyle.searchHover == 1) {
                    $("#woyaocha").append('<iframe src=' + data.boxUrl + ' class="mainCon2" width="100%" height="' + data.boxHeight + 'px"  frameborder="0"></iframe>')
                } else {
                    $("#woyaocha").append('<iframe src=' + data.boxUrl + '  width="100%" height="' + data.boxHeight + 'px"  frameborder="0"></iframe>')
                }

                $(".mainCon").css("display", "none");
                return;
            } else {
                $(".mainCon").css("display", "block");
            }
            //筛选器站群
            if (searchStyle.siteGroupStyle == 3 && (type == '站群' || siteCode == '5116000002' || siteCode == '3400000001')) {
                if (stringIsEmpty(data.sonSitesCondition)) {
                    return
                }
                siteGroup3(data);
            }


            //if(resultCount==0&&stringIsEmpty(searchResultAll.thematic)&&stringIsEmpty(searchResultAll.searchLeader)&&(stringIsEmpty(data.classification)||data.classification.style != '1')){
            if (resultCount == 0) {
                if (true) {//中文
                    $("#fullSiteSpan").text(allSearchWord)
                    $(".searchNotResults").css("display", "block")
                }
                //判断是否有自定义提示内容
                if (stringNotEmpty(searchStyle.noFoundTips)) {
                    //清空原有内容
                    $("#listTips").html("")
                    //填充自定义内容
                    $("#listTips").html(searchStyle.noFoundTips)
                }

            }


            //左侧内容
            if ((type != '图片' && type != '视频') || (type == '图片' && (stringIsEmpty(searchResultAll.searchTotal) || stringIsEmpty(searchResultAll.Images))) || (type == '视频' && stringIsEmpty(searchResultAll.searchTotal))) {
                //筛选条件
                var wordPlace = $('#wordPlace').val();
                if (conditionsPattern == 0) {
                    //搜标题还是搜全文
                    if (wordPlace == 0) {
                        $('#selectRange').text(data.conditionArrayResult[5]);
                        $('#selectRangeValue').val(0);
                    } else if (wordPlace == 1) {
                        $('#selectRange').text(data.conditionArrayResult[6]);
                        $('#selectRangeValue').val(1);
                    }
                } else {
                    //搜标题还是搜全文
                    if (wordPlace == 0) {
                        $('#selectRange').text(data.conditionArrayResult[5]);
                        $('#selectRangeValue').val(0);
                    } else if (wordPlace == 1) {
                        $('#selectRange').text(data.conditionArrayResult[6]);
                        $('#selectRangeValue').val(1);
                    }

                    if (data.wordPlaceStamp == 1) {
                        $('.searchListTabBox li').eq(0).addClass("active");
                        $('.searchListTabBox li').eq(1).removeClass("active");
                        $('#selectRangeValue').val(1);
                    } else if (data.wordPlaceStamp == 0) {
                        $('.searchListTabBox li').eq(1).addClass("active");
                        $('.searchListTabBox li').eq(0).removeClass("active");
                        $('#selectRangeValue').val(0);
                    }
                    $(".searchListTabBox").css('display', 'block')
                }

                //根据响应参数获取时间范围
                var timeStamp = data.timeStamp;
                var searchDateText = "时间不限";
                if (language == 2) {
                    searchDateText = "No time limit";
                    //英文
                    if (timeStamp == 1) {
                        searchDateText = "Within 1 year";
                    } else if (timeStamp == 2) {
                        searchDateText = "Within 1 month";
                    } else if (timeStamp == 3) {
                        searchDateText = "Within 1 week";
                    } else if (timeStamp == 4) {
                        searchDateText = "Within 1 day";
                    } else if (timeStamp == 5) {
                        searchDateText = "Other range";
                    }
                } else {
                    if (timeStamp == 1) {
                        searchDateText = "1年内";
                    } else if (timeStamp == 2) {
                        searchDateText = "1月内";
                    } else if (timeStamp == 3) {
                        searchDateText = "1周内";
                    } else if (timeStamp == 4) {
                        searchDateText = "1日内";
                    } else if (timeStamp == 5) {
                        searchDateText = "自定义";
                    }
                }

                $("#timeRange").text(searchDateText);
                $("#timeRangeValue").val(timeStamp);


                //附件参数回显
                var fileType = $("#fileType").val()
                if (fileType == '') {
                    fileType = '全部格式'

                    if (language == 2) {
                        //英文
                        fileType = "all formats";
                    }
                    $('#fileTypeRangeValue').val(0);
                } else if (fileType == '1') {
                    fileType = 'WORD'
                    $('#fileTypeRangeValue').val(1);
                }
                if (fileType == '2') {
                    fileType = 'PPT'
                    $('#fileTypeRangeValue').val(2);
                }
                if (fileType == '3') {
                    fileType = 'PDF'
                    $('#fileTypeRangeValue').val(3);
                }
                if (fileType == '4') {
                    fileType = 'EXCEL'
                    $('#fileTypeRangeValue').val(4);
                }
                if (fileType == '5') {
                    fileType = 'TXT'
                    $('#fileTypeRangeValue').val(5);
                }
                if (fileType == '6') {
                    fileType = 'ZIP'
                    $('#fileTypeRangeValue').val(6);
                }
                $("#fileTypeRange").html(fileType);
                //  $("#fileTypeRangeValue").val(fileType);


                //默认/相关度/时间
                var orderBy = $("#orderBy").val();
                var orderByText = "";
                if (language == 2) {
                    //英文
                    if (orderBy == '0') {
                        orderByText = "by default";
                    } else if (orderBy == '1') {
                        orderByText = "by date";
                    } else if (orderBy == '2') {
                        orderByText = "by relativity";
                    } else if (orderBy == '3') {
                        orderByText = "Time range asc";
                    }
                } else {
                    if (orderBy == '0') {
                        orderByText = "默认排序";
                    } else if (orderBy == '1') {
                        orderByText = "按时间倒序";
                    } else if (orderBy == '2') {
                        orderByText = "按相关度";
                    } else if (orderBy == '3') {
                        orderByText = "按时间正序";
                    }
                }

                $("#orderWayRange").text(orderByText);
                $('#orderWayRangeValue').val(orderBy)


                //智能纠错
                if (stringNotEmpty(searchResultAll.searchProposal)) {
                    $("#errorCorrection").html(" <i class=\"icon icon-searchResults\"></i>\n" +
                        "<span>" + conditionArrayResult[20] + "“<b id=\"searchProposal\">" + searchResultAll.searchProposal + "</b>”" + conditionArrayResult[21] + "：\n" +
                        " <a herf=\"javascript:void(0)\" onclick=\"searchProcess(this.id, 0)\" id=" + allSearchWord + " style=\"cursor: pointer\">" + allSearchWord + "</a></span>")
                    $("#errorCorrection").css("display", "block");
                }

                //政策栏目
                if (stringNotEmpty(data.classification) && data.classification.style == '1') {
                    var html = govDocTemplate(data);
                    $(".resultConBox").append(html);
                    //加载右侧发文时间统计
                    initYearRight();
                    $(".pubSormListBox .moreTopical").each(function () {
                        if (stringNotEmpty($(this).attr("class")) && $(this).attr("class").indexOf("active") >= 0) {
                            showTopicalPubName('moreTopical');
                            return;
                        }
                    })
                    $(".pubSormListBox .morePubName").each(function () {
                        if (stringNotEmpty($(this).attr("class")) && $(this).attr("class").indexOf("active") >= 0) {
                            showTopicalPubName('morePubName');
                            return;
                        }
                    })
                    //分页插件
                    $(".pagination1").css("display", "block");
                    showPagetion2();
                    isPageLoad = true;
                    $(".pagination ul  .active a").css('background-color', styleColor);

                    $(".resultConBox").css("display", "block");
                    lrFixFooter("#footer");
                    //各栏目数量
                    debugger
                    oldSearchWord = allSearchWord
                    if (conditionsPattern == 1) {
                        conditionsPatternStatus = true;
                        searchProcessJudge();
                    }

                    /*初始化Cookie*/
                    setUserCookie($("#allSearchWord").val(), data.searchUseTime, data.uc);

                    return;
                }

                language = data.language;
                //地域搜索
                // if(stringNotEmpty(areaSearch)&&stringNotEmpty(data.areaSearchFlag)&&data.areaSearchFlag=="1"&&stringNotEmpty(data.city)){
                if (stringNotEmpty(data.city_search) && data.city_search == "1") {
                    var areaHtml = "";
                    if (language == 2) {
                        //英文站点
                        areaHtml += "  <H3 style=\"font-size:18px;\">Based on your location, we recommend your search results for <span style=\"color:red;\">" + data.city + "</span>";
                        areaHtml += "<button onclick=\"cancelAreaSearch()\" class=\"cancelButton\">cancel</button></H3>";
                    } else {
                        areaHtml += "  <H3 style=\"font-size:18px;\">根据您的位置,我们推荐您<span style=\"color:red;\">" + data.city + "</span>的搜索结果";
                        areaHtml += "<button onclick=\"cancelAreaSearch()\" class=\"cancelButton\">取消</button></H3>";
                    }

                    $("#areaSearchInfo").html("");
                    $("#areaSearchInfo").append(areaHtml);
                    //   $("#areaSearchInfo span").text(data.city);
                    $("#areaSearchInfo").css("display", "block");
                }

                //label筛选
                if (stringNotEmpty(data.labelCondition)) {

                    $(".filter-label a").html(data.labelCondition + "<i></i>");
                    $(".filter-label").css("display", "block");

                }
                if (stringNotEmpty(searchResultAll.existInCacheBox) && searchResultAll.existInCacheBox.template == '2') {
                    $("#dkLayerBox").load("./common/dkLayerBox.html");
                }
                //地理名片
                // if(stringNotEmpty(data.locationCardTemplate) && stringNotEmpty(searchResultAll.total) && searchResultAll.total>0){
                if (stringNotEmpty(data.locationCardTemplate)) {
                    locationCard(data.locationCardTemplate)
                }

                //多个领导人
                if (stringNotEmpty(searchResultAll.searchLeaderMore)) {
                    searchLeaderMore(searchResultAll);
                }
                //单个领导人
                if (stringNotEmpty(searchResultAll.searchLeader)) {
                    searchLeader(searchResultAll);
                }

                //专题置顶

                if (stringNotEmpty(searchResultAll.thematic)) {
                    thematic(searchResultAll.thematic);
                }
                //题区块切换
                if (objectNotEmpty(searchResultAll.thematicLabels)) {
                    thematicLabels(searchResultAll.thematicLabels);
                }

                //相关标题和内容
                if (stringNotEmpty(data.titleContents)) {
                    relateTitleContents(data.titleContents);
                }
                //惠民地图
                if (stringNotEmpty(data.mapWord)) {
                    mapWord(data, language)
                }

                //政务服务直达-tab切换版本
                var labels = [];
                if (stringNotEmpty(data.labelHNs)) {
                    labels = data.labelHNs.split(",")
                }
                if (searchResultAll.total != 0 && stringNotEmpty(data.govTemplate) && data.govTemplate.style == 0 && (type == '全部' || type == '站群') && (labels.length != 1 || stringIsEmpty(data.labelHNs)) && objectNotEmpty(searchResultAll.govTemplate)) {
                    zwzdTab(searchResultAll.govTemplate);
                }

                //政务服务直达--竖版
                if (searchResultAll.total != 0 && stringNotEmpty(data.govTemplate) && data.govTemplate.style == 1 && (type == '全部' || type == '站群') && (labels.length != 1 || stringIsEmpty(data.labelHNs)) && objectNotEmpty(searchResultAll.govTemplate)) {
                    zwzd(searchResultAll.govTemplate);
                }

                //置顶稿件
                if (searchResultAll.total != 0 && stringNotEmpty(data.preArticlesList) && (type == '全部')) {
                    preArticle(data.preArticlesList);
                }

                //框计算通用版
                if (stringNotEmpty(searchResultAll.existInCacheBox) && searchResultAll.existInCacheBox.template == 0) {
                    $("#boxComputer .login-box-info").html('<iframe src=' + searchResultAll.existInCacheBox.url + ' frameborder="0" width="100%" height=' + searchResultAll.existInCacheBox.height + ' id="boxComputerIframe" ></iframe>')
                    $("#boxComputer").css("display", "block");
                }
                //最新消息
                if (stringNotEmpty(searchResultAll.newsInfo) && stringIsEmpty(searchResultAll.searchLeader)) {
                    newsInfo(searchResultAll.newsInfo)
                }
                //基本搜索内容展示
                if (stringNotEmpty(searchResultAll.searchTotal)) {
                    if (stringNotEmpty(data.classification) && data.classification.style == '2') {
                        bsznList(data);
                    } else {
                        wordGuideList(data)
                    }
                }

                $(".styleColor").css('background-color', styleColor);

                // 最新消息内容字体大小
                var messageSize = searchStyle.messageSize;
                $(".newInfoFont").css('fontSize', messageSize);
                //标题字体大小
                var titleSize = searchStyle.titleSize;
                $(".titleFont").css('fontSize', titleSize);
                // 摘要字体大小
                var summarySize = searchStyle.summarySize;
                $(".summaryFont").css('fontSize', summarySize);
                //控制带有文号的摘要的表格的高度
                $(".wordGuide .listTable td .introTd").css('height', summarySize * 2 + 10);
                // 来源日期字体大小
                var sourceDateSize = searchStyle.sourceDateSize;
                $(".sourceDateFont").css('fontSize', sourceDateSize);
                // 栏目标签字体大小
                var columnLabelSize = searchStyle.columnLabelSize;
                $(".columnLabel").css('fontSize', columnLabelSize);

                //底部相关
                if (stringNotEmpty(searchResultAll.recommendWord)) {
                    recommendWord(searchResultAll.recommendWord)
                }

            }
            //右侧内容
            if (type != '图片' && type != '视频') {
                //右侧相关领导
                if (webConfig.indexOf("相关领导推荐") > -1 && stringNotEmpty(searchResultAll.searchLeaders) && type != "站群" && stringNotEmpty(data.leaderGroupsInfo)) {
                    relateLeaders(data);
                }
                //站群
                if (type == '站群') {
                    //树状站群
                    if (searchStyle.siteGroupStyle == 1) {
                        siteGroup2(data);
                    }
                    //普通站群
                    if (searchStyle.siteGroupStyle == 0 && stringNotEmpty(data.sonSites)) {
                        siteGroup(data);
                    }
                }

                //智能推荐
                if (stringNotEmpty(searchResultAll.intelligentRecommend)) {
                    intelligentRecommend(searchResultAll.intelligentRecommend);
                }

                //热搜资源
                if (stringNotEmpty(data.hotArticleRange) && stringNotEmpty(data.hotArticleRange.total) && data.hotArticleRange.total > 0 && stringNotEmpty(data.hotArticleRange.data)) {
                    hotArticleRange(data.hotArticleRange.data, data.language)
                }
                //搜索排行
                if (webConfig.indexOf("搜索排行") > -1 && stringNotEmpty(data.hotWordsRange) && stringNotEmpty(data.hotWordsRange.total) && data.hotWordsRange.total > 0 && stringNotEmpty(data.hotWordsRange.data)) {
                    hotWordsRange(data.hotWordsRange.data, data.language)
                }
                //相关业务系统
                if (stringNotEmpty(searchResultAll.relatedService)) {

                    showRelateRecommend1(searchResultAll.relatedService);
                }
                //相关机构
                if (stringNotEmpty(searchResultAll.relatedOrganize)) {

                    showRelateRecommend2(searchResultAll.relatedOrganize);
                }
                if (stringNotEmpty(data.titleContents) || (stringNotEmpty(searchResultAll.relatedOrganize) && !searchResultAll.organizePosition == 0) || (stringNotEmpty(searchResultAll.relatedService) && !searchResultAll.servicePosition == 0)) {
                    $(".relatezwfwTabBox").css("display", "block");
                }

                //右侧相关推荐
                showRelateRecommend(searchResultAll.recommendRelateMsg);

                //搜搜历史
                if (stringNotEmpty(data.recentSearchlinkedList)) {
                    if (webConfig.indexOf("搜索记录") > -1) {
                        recentSearchRecords(data.recentSearchlinkedList);
                    }
                }
                //关联词推荐
                if (stringNotEmpty(data.hintReleationMap)) {
                    showReleationWordDiv(data.hintReleationMap);
                }
            }
            $(".downMenuBox").css("display", "block");

            if (type == '图片' || type == '视频') {
                //图片视频栏目不展示筛选模块
                $(".downMenuBox").css("display", "none");

                if (type == '图片' && stringNotEmpty(searchResultAll.Images)) {
                    for (var i = 0; i < searchResultAll.Images.length; i++) {
                        var searchResult = searchResultAll.Images[i];
                        if (stringNotEmpty(searchResult.ossUrl)) {
                            var title = searchResult.title.replaceAll('<span>', '').replaceAll('</span>', '');
                            var alt = title.length > 12 ? title.substring(0, 12) : title;
                            var text = title.length > 15 ? title.substring(0, 15) : title;
                            var imgUrl = OSSPREFIXOFFICE + searchResult.ossUrl;
                            if (searchResultAll.searchCondition.siteCode == 'N000007082') {
                                imgUrl = searchResult.url;
                            }
                            var html = '<div class="box"><a href=' + searchResult.titleUrl + ' target="_blank" title="">\n' +
                                '            <img class="image_box" src=' + imgUrl + ' alt="' + alt + '" title="' + title + '">\n' +
                                '            <span>' + text + '</span>' +
                                '       </a></div>';
                            $("#masonry").append(html);
                        }
                    }
                }
                if (type == '视频' && stringNotEmpty(searchResultAll.searchTotal)) {
                    for (var i = 0; i < searchResultAll.searchTotal.length; i++) {
                        var searchResult = searchResultAll.searchTotal[i];
                        if (stringNotEmpty(searchResult.video)) {
                            for (var j = 0; j < searchResult.video.length; j++) {
                                var video = searchResult.video[j];
                                if (stringNotEmpty(video.ossUrl)) {
                                    var url = video.ossUrl;
                                    var title = searchResult.title.replaceAll('<span>', '').replaceAll('</span>', '');
                                    var alt = title.length > 12 ? title.substring(0, 12) : title;
                                    var text = title.length > 15 ? title.substring(0, 15) : title;
                                    var html = '<div class="box"><a href=' + searchResult.url + ' target="_blank" title="">\n' +
                                        '            <img class="image_box" src=' + OSSPREFIXOFFICE + url + ' alt=\'' + alt + '\' title=\'' + title + '\'>\n' +
                                        '            <span>' + text + '</span>' +
                                        '            <img class="video_ico" src="../static/images/video_ico.png" />' +
                                        '       </a></div>';
                                    $("#masonry").append(html);
                                }
                            }

                        }
                    }
                }
                //   $(".results-list").css("display","none");


                $(".pagination").remove();
                var pagination = ' <div class="pagination clearfix" style="margin-bottom: 70px;">\n' +
                    '                <ul id="pageInfo"></ul>\n' +
                    '            </div>'
                $(".masonryContain").append(pagination);

                magnify('.imagecontainer', 'a');


            }


            //分页插件
            $(".pagination").css("display", "block");
            if (stringNotEmpty(searchResultAll.searchCondition)) {
                let pageSizeResult = searchResultAll.searchCondition.pageSize;
                if (pageSizeResult > 10) {
                    showPagetionWithPageSize(pageSizeResult);
                } else {
                    showPagetion();
                }
            } else {
                showPagetion();
            }
            isPageLoad = true;
            $(".pagination ul  .active a").css('background-color', styleColor);
            oldSearchWord = allSearchWord;
            //各栏目数量
            if (conditionsPattern == 1) {
                conditionsPatternStatus = true;
                searchProcessJudge();
            }


            /*初始化Cookie*/
            setUserCookie($("#allSearchWord").val(), data.searchUseTime, data.uc);

        }
        if(requestData.siteCode==siteCode&& !requestData.sonSiteCode){
            console.log($('#channel_downSelect_1_check').hasClass('checkbox_true_full'))
			console.log(requestData.siteCode)
            
            $('.pubSortListBox .shixianbumen .sortListCon:first-child ul li').addClass('active');
             console.log($('#channel_downSelect_1_check').hasClass('checkbox_true_full'))
            if($('#channel_downSelect_1_check').hasClass('checkbox_true_full')){
                console.log($('#channel_downSelect_1_check').hasClass('checkbox_true_full'))
                $('.shixianbumen .sortListCon ul li:first-child').removeClass('active')
            }
        }
       
		if(requestData.siteCode==siteCode){
            for(var i=0;i<requestData.sonSiteCode.split(',').length;i++){
                $('.sortListCon ul li').each(function(){
                    if(requestData.sonSiteCode.split(',')[i]==$(this).find('a').attr('id')){
                        $(this).addClass('active');
                        console.log($(this).css('display'));
                        requestData.sonSiteCode.length == 1 ? $("#resultTotal span").prepend($(this).css('display')=='list-item'?' '+$(this).find('a').attr('title'):'') : '';
                    }
                })
            }
		}
    })
}

/**
 * 政务服务展示
 * @param
 */
function bsznList(data) {
    var html = '';
    for (var i = 0; i < searchResultAll.searchTotal.length; i++) {
        var searchResult = searchResultAll.searchTotal[i];
        if (stringNotEmpty(searchResult.title)) {
            html += ' <li><div class="listDiv clearfix">';
            if (stringIsEmpty(data.bsTemplates) || data.bsTemplates.indexOf('bs_zxbl') < 0 || stringIsEmpty(searchResult.serviceEntryURL)) {
                if (searchStyle.pageWidth == 0) {
                    html += '<div class="fl tit" style="width: 616px !important;">'
                } else {
                    html += '<div class="fl tit" style="width: 462px !important;">'
                }
            } else {
                html += '<div class="fl tit">';
            }
            html += '<a href=' + searchResult.url + ' target="_blank" >';
            if (stringNotEmpty(searchResult.address.locationProvince) || stringNotEmpty(searchResult.address.locationCity) || stringNotEmpty(searchResult.address.locationCounty)) {
                html += '<span class="blue">【 ' + searchResult.address.locationProvince;
                if (stringNotEmpty(searchResult.address.locationCity)) {
                    html += '&nbsp;' + searchResult.address.locationCity;
                }
                if (stringNotEmpty(searchResult.address.locationCounty)) {
                    html += '&nbsp;' + searchResult.address.locationCounty;
                }
                html += '】</span>';
            }
            html += '【' + searchResult.title + '】</a></div>'
            if (stringNotEmpty(searchResult.govWork)) {
                html += ' <a class="fr btnBszn" href="javascript:;" onclick="showDetail(this,1)" '
            } else {
                html += '<a class="fr btnBszn" href=' + searchResult.url + ' target="_blank"'
            }
            html += 'style="margin-left: 7px;background-color: ' + searchStyle.color + '">\n' +
                '           办事指南<span class="triangle-down"></span>\n' +
                '    </a>'
            if (stringNotEmpty(data.bsTemplates) && data.bsTemplates.indexOf('bs_zxbl') > -1 && stringstringNotEmptyEmpty(searchResult.serviceEntryURL)) {
                html += '<a class="fr btnBszn onlineDeal" target="_blank"  href=' + searchResult.serviceEntryURL + ' style="margin-left: 7px;background-color: ' + searchStyle.color + '">\n' +
                    '          在线办理\n' +
                    '       </a>'
            }
            html += ' </div>'
            if (stringNotEmpty(searchResult.govWork)) {
                html += '<div class="columnList"><div class="listInteractive">'
                html += getServiceTemplate1(data.bsTemplates, searchResult)
                html += ' </div>\n' +
                    '   <div>\n' +
                    '        <a href=' + searchResult.url + ' target="_blank" style="color: #265eb0;text-decoration: underline;">更多>></a>\n' +
                    '    </div>\n' +
                    '    <div class="btnHideBox">\n' +
                    '         <a href="javascript:;" onclick="showDetail(this,2)">收起\n' +
                    '                 <span class="triangleGray-down"></span>\n' +
                    '         </a>\n' +
                    '     </div>\n' +
                    ' </div>'
            }
            html += '</li>'
        }
    }
    $(".bsznListBox ul").append(html);
    $(".bsznListBox").css("display", "block");
}

/**
 * 基本搜索内容展示
 * @param
 */
function wordGuideList(data) {

    for (var i = 0; i < searchResultAll.searchTotal.length; i++) {
        var searchResult = searchResultAll.searchTotal[i];
        html = "<div class=\"wordGuide Residence-permit www\" id=" + i + ">";

        if ((type == '全部' || type == '站群') && searchResultAll.searchCondition.pageNum == 0 && ((stringIsEmpty(data.imageLoction) && i == 2) || data.imageLoction == i + 1) && stringNotEmpty(searchResultAll.imageHomePage) && data.imageLoction <= data.totalSearch) {
            //图片位置
            if (webConfig.indexOf("搜索结果含图片搜索") > -1) {
                html += getImageHtml();
            }

        } else if ((type == '全部' || type == '站群') && searchResultAll.searchCondition.pageNum == 0 && ((stringIsEmpty(data.videoLoction) && i == 3) || data.videoLoction == i + 1) && stringNotEmpty(searchResultAll.videoHomePage) && data.videoLoction <= data.totalSearch) {
            //视频位置
            if (webConfig.indexOf("搜索结果含视频搜索") > -1) {
                html += getVideoHtml();
            }
        } else {//正常位置结果
            //数据类型
            var dataType = 0; //正常
            if (stringNotEmpty(searchResult.govDoc) && webConfig.indexOf("文号表格") > -1 && stringNotEmpty(searchResult.govDoc.docNum)) {
                dataType = 1  //政策文件
            }
            if (stringNotEmpty(searchResult.govWork) && webConfig.indexOf("办事模板") > -1 && stringNotEmpty(data.bsTemplate)) {
                dataType = 2  //办事模板
            }
            //标签+标题行
            html += "<div class=\"bigTit clearfix\">"
            //标签展示
            if (data.showLabel == '1' && stringNotEmpty(searchResult.label) && stringNotEmpty(searchResult.label.trim())) {
                if (webConfig.indexOf('标签筛选') > -1) {
                    html += "<span class=\"fl columnLabel styleColor\" style=\"cursor: pointer;\" onclick=\"searchProcessJudge('','','" + searchResult.label + "')\" >";
                } else {
                    html += "<span class=\"fl columnLabel styleColor\" >"
                }
                if (siteCode == '3210000002') {
                    html += searchResult.siteName;
                } else {
                    html += searchResult.label;
                }
                html += "</span>";
            }
            //标题
            var title = "";
            if (stringNotEmpty(searchResult.title)) {
                title = searchResult.title;
            }
            title = title.replaceAll('<span>', '');
            title = title.replaceAll('</span>', '');
            html += "<a href=" + searchResult.url + " target=\"_blank\" data='' class=\"fl titleFont permitT titleSelf\""
                + "class=\"fl titleFont permitT titleSelf\" style=\"width: 487px;white-space: nowrap\" title=" + title + ">";
            if (searchResult.column == '微信' && siteCode == '1500000001') {
                html += "<img src=\"../static/images/timg.jpg\" width=\"20px\">";
            }
            html += searchResult.title + "</a></div>";

            if (dataType == 1) {//政策文件
                html += getGovDocHtml(searchResult);
            } else if (dataType == 2) {//办事数据
                if (stringNotEmpty(data.templateBean) && data.templateBean.templateStyle == 1) {
                    html += getServiceTemplate1(data, searchResult);
                } else {
                    html += getServiceTemplate(data, searchResult)
                }

            } else if (dataType == 3) {//数据集   没有数据，暂无法验证

            } else if (dataType == 4) {//互动交流  没有数据，暂无法验证

            }
            //附件（非普通数据）
            if (dataType != 0 && stringNotEmpty(searchResult.appendix)) {
                html += getAppendixHtml(data.fileType, searchResult.appendix);
            }
            //主体部分
            html += "<div class=\"listInfoCon clearfix \">";
            if (dataType == 0 && stringNotEmpty(searchResult.image) && searchResult.image.length > 0 && data.thumbnail_open == "1") {//带缩略图
                html += "<div class=\"listImg fl\">\n" +
                    "    <div class=\"imgBox\">\n" +
                    "        <img style='height: 76px;width: 120px;max-width: 120px' src=\"" + OSSPREFIXOFFICE + searchResult.image[0].ossUrl + "\"></div></div>";
                html += "<div class=\"listIntro fl\">";
            } else {//不带缩略图
                html += "<div class=\"listIntro wh100 fl\">";
            }
            if (dataType == 0) {  //摘要
                if (stringNotEmpty(searchResult.content)) {
                    html += " <p class=\"summaryFont\">" + searchResult.content + "</p>";
                }
            }
            //附件（普通数据）
            if (dataType == 0 && stringNotEmpty(searchResult.appendix)) {
                html += getAppendixHtml(data.fileType, searchResult.appendix);
            }

            //日期
            html += "<p class=\"time\">\n" +
                "   <a class=\"sourceDateFont permitU\" href=" + searchResult.url + " target=\"_blank\">";
            if (siteCode == '3210000002') {
                html += searchResult.label;
            } else {
                html += searchResult.siteName;
            }
            html += " </a><span class=\"sourceDateFont\">" + searchResult.pubDate.substring(0, 10) + "</span></p>"
            //相似文章
            if (webConfig.indexOf("相似文章折叠") > -1 && stringNotEmpty(searchResult.likeDoc)) {
                html += "<div class=\"similarArticles\">\n" +
                    "       <h1 style='line-height: 22px;'>\n" +
                    "          <i class=\"icon-articles icon-articlesTit fl\"></i>\n" +
                    "           <span onclick=\"similarArticlesFolding('" + (i + 1) + "')\">" + conditionArrayResult[32] + "<span style='color: red;font-weight: bold'>" + searchResult.likeDoc.length + "</span>条" + "</span>\n" +
                    "           <i class=\"icon-articles icon-articlesTime fr\" id=\"similarArticles" + (i + 1) + "\" onclick=\"similarArticlesFolding('" + (i + 1) + "')\"></i>\n" +
                    "        </h1>\n" +
                    "        <div class=\"similarArticlesList\" id=\"contents" + (i + 1) + "\" style=\"display: none;\">\n" +
                    "            <ul>";
                for (var j = 0; j < searchResult.likeDoc.length; j++) {
                    var likeDoc = searchResult.likeDoc[j]
                    html += " <li class=\"clearfix\">\n" +
                        "       <a class=\"fl columnLabel styleColor\" style='text-align: center;'>" + likeDoc.label + "</a>\n" +
                        "       <a href=" + likeDoc.url + " target=\"_blank\" class=\"fl\" data=" + likeDoc.label + ">" + likeDoc.title + "</a>\n" +
                        "       <span class=\"fr\">" + likeDoc.pubDate.substring(0, 10) + "</span>\n" +
                        "   </li>"
                }
                html += "</ul> </div></div>";
            }
            html += "</div></div>";
        }

        html += " </div>";
        $("#wordGuideList").append(html)
        style();
    }
}

/**
 * 标题宽度调整
 */
function style() {
    var columnLabel = "";
    var widths = 0;
    var width = 0;
    var widthsTotal = 0;
    var valueSpan = "";
    if (pageWidth == '0') {
        widthsTotal = 725;
    } else {
        widthsTotal = 585;
    }
    $('.titleSelf').each(function () {
        columnLabel = $(this).parent().find(".columnLabel");
        if (columnLabel.length > 0) {
            valueSpan = columnLabel.text();
            if (valueSpan != null) {
                valueSpan = valueSpan.replace(/\s+/g, "");//替换所有空格
            }
            if (valueSpan == '' || valueSpan == null || valueSpan == "undefined") {
                columnLabel.css({"width": "0px", "height": "0px", "padding": "0px"});
                $(this).css("width", widthsTotal + "px");
            } else {
                widths = columnLabel[0].offsetWidth;
                width = widthsTotal - widths;

                $(this).css("width", width + "px");
            }
        } else {
            $(this).css("width", widthsTotal + "px");
        }
    })
}

/**
 * 图片位置
 * @param
 */
function getImageHtml() {
    var picCount = 4;
    if (searchStyle.pageWidth == 0) {
        picCount = 5;
    }
    picCount = searchResultAll.imageHomePage.length > picCount ? picCount : searchResultAll.imageHomePage.length;
    var searchWord = allSearchWord;
    if (stringNotEmpty(searchResultAll.searchProposal)) {
        searchWord = searchResultAll.searchProposal.replaceAll("@", "");
    } else {
        searchWord = allSearchWord.replaceAll("@", "");
    }

    var html = '<div  style="font-size: 16px;color: #0042a2;text-align: left;margin-bottom: 10px">\n' +
        '            <div class="wordGuide-images" style="cursor: pointer;" onclick="changeColumn(this)" id="图片">' + searchWord + '</div>\n' +
        '            <a href="javascript:void(0);" onclick="changeColumn(this)" style="font-size: 16px;color: #0042a2;" target="_self" id="图片">' + conditionArrayResult[57] + '</a>\n' +
        '    </div>';
    html += ' <div id="showImages2" >';
    for (var i = 0; i < picCount; i++) {
        var imageHomePage = searchResultAll.imageHomePage[i];
        var imgUrl = OSSPREFIXOFFICE + imageHomePage.ossUrl;
        if (siteCode == 'N000007082') {
            imgUrl = imageHomePage.url;
        }
        html += ' <div class=\'box masonry-brick \'>\n' +
            '        <a href=' + imageHomePage.titleUrl + ' target="_blank"> <img class="image_box" src=' + imgUrl + '></a>\n' +
            '   </div>'
    }
    return html;
}

/**
 * 视频位置
 * @param
 */
function getVideoHtml() {
    var picCount = 4;
    if (searchStyle.pageWidth == 0) {
        picCount = 5;
    }
    picCount = searchResultAll.videoHomePage.length > picCount ? picCount : searchResultAll.videoHomePage.length;
    var searchWord = allSearchWord;
    if (stringNotEmpty(searchResultAll.searchProposal)) {
        searchWord = searchResultAll.searchProposal.replaceAll("@", "");
    } else {
        searchWord = allSearchWord.replaceAll("@", "");
    }

    var html = '<div style="font-size: 16px;color: #0042a2;text-align: left;margin-bottom: 10px">\n' +
        '             <div class="wordGuide-images" style="cursor: pointer;" onclick="changeColumn(this)" id="视频">' + searchWord + '</div>' +
        '            <a href="javascript:void(0);" onclick="changeColumn(this)" style="font-size: 16px;color: #0042a2;" target="_self" id="视频">' + conditionArrayResult[58] + '</a>\n' +
        '    </div>';
    html += '  <div id="showVideos2" style="margin-top: 10px;height: 100px" >';
    for (var i = 0; i < picCount; i++) {
        var videoHomePage = searchResultAll.videoHomePage[i];
        var imgUrl = OSSPREFIXOFFICE + videoHomePage.ossUrl;
        if (siteCode == 'N000007082') {
            imgUrl = videoHomePage.url;
        }
        html += '  <div class=\'photoBox\'>\n' +
            '        <a href=' + videoHomePage.titleUrl + ' target="_blank"> <img class="image_box" src=' + imgUrl + '><div class=\'videoPic\'><div></div></div></a>\n' +
            '   </div>'
    }
    return html;
}

/**
 * 办事数据 双列
 * @param
 */
function getServiceTemplate(data, searchResult) {
    var html = '<table class="listTable zwfw zwfwTable" style="background: #FCFCFC;border-radius: 4px;border: 1px solid #E1E1E1">';
    var bsTemplates = data.bsTemplate;
    var govWork = searchResult.govWork;
    var siteAddress = data.siteAddress;
    var siteCode = data.siteCode;
    for (var i = 0; i < bsTemplates.length; i++) {
        var BSInfo = bsTemplates[i];
        html += '<tr>';
        var td0 = '<td style="width: 595px;text-align: left;vertical-align:middle" colspan="4"><div><span style="font-weight: bold;color: #333333;">'
        if (BSInfo == 'bs_result') {
            html += td0 + '审批结果：</span>' + searchResult.govWork.bs_result + '</div></td>'
        } else if (BSInfo == 'bs_bldz') {
            html += td0 + '办理地址：</span><span style="font-size: 14px;color: #585858;" class="bsdzInfo">' + searchResult.govWork.bs_bldz + '</span>';
            // if(stringNotEmpty(searchResult.govWork.bs_bldz)&&webConfig.indexOf("办事地图")>-1){
            //     html+='<a href="javascript:void(0)" id="bldz" onclick="dianwo(\''+searchResult.govWork.bs_sljg+'\',this,siteAddress)">\n' +
            //         '           <img src="../static/images/mapIcon.png" class="mapIcon"><span class="mapGo" style="color: white">到这去</span>\n' +
            //         '  </a>';
            // }
            html += '</div></td>'
        }
        if (BSInfo == 'abstracts') {
            html += td0 + '摘要：</span>' + searchResult.abstracts + '</div></td>';
        } else {
            var td1 = '<td style="width: 295px;text-align: left;vertical-align:middle">'
            var td2 = '<td style="width: 300px;text-align: left;vertical-align:middle">'


            var BSInfos = BSInfo.split(",");
            for (var j = 0; j < BSInfos.length; j++) {
                var td = ''
                var BSInfoItem = BSInfos[j];
                var style = 'style="white-space: nowrap;background: #F6F6F6"';
                if (BSInfoItem == 'bs_zxbl') {
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">在线办理：</span><div><td>'
                    if (stringNotEmpty(searchResult.serviceEntryURL)) {
                        td += '<a href=' + searchResult.serviceEntryURL + ' target="_blank" style="color:#0042a2;text-decoration:underline">立即办理</a>';
                    }
                } else if (BSInfoItem == 'bs_type') {
                    //td='<span style="font-weight: bold;color: #333333;">事项类别：</span>'+govWork.bs_type
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">事项类别：</span><div></td><td><div style="cursor: pointer" title="' + govWork.bs_type + '">' + govWork.bs_type + '</div></td>';
                } else if (BSInfoItem == 'bs_bldx') {
                    //td='<div><span style="font-weight: bold;color: #333333;">办理对象：</span>'+govWork.bs_bldx
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">办理对象：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_bldx + '">' + govWork.bs_bldx + '</div></td>';
                } else if (BSInfoItem == 'bs_sljg') {
                    //td='<div><span style="font-weight: bold;color: #333333;">受理机构：</span>'+govWork.bs_sljg
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">受理机构：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_sljg + '">' + govWork.bs_sljg + '</div></td>';
                } else if (BSInfoItem == 'bs_city') {
                    //td='<div><span style="font-weight: bold;color: #333333;">所属地市州：</span>'+govWork.bs_city
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">所属地市州：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_city + '">' + govWork.bs_city + '</div></td>';
                } else if (BSInfoItem == 'bs_level') {
                    //td='<div><span style="font-weight: bold;color: #333333;">办事层级：</span>'+govWork.bs_level
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">办事层级：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_level + '">' + govWork.bs_level + '</div></td>';
                } else if (BSInfoItem == 'bs_zgbm') {
                    //td='<div title'+searchResult.govWork.bs_bldh+'><span style="font-weight: bold;color: #333333;">决定机构：</span>'+govWork.bs_zgbm
                    // td='<td '+style+'><div><span style="font-weight: bold;color: #333333;">决定机构：</span></div></td><td><div>'+govWork.bs_zgbm+'</div></td>';
                    if (siteCode == "3405000046") {
                        td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">所属部门：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_zgbm + '">' + govWork.bs_zgbm + '</div></td>';
                    } else {
                        td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">决定机构：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_zgbm + '">' + govWork.bs_zgbm + '</div></td>';
                    }
                } else if (BSInfoItem == 'bs_bldh') {
                    //td='<div  title='+searchResult.govWork.bs_bldh+'><span style="font-weight: bold;color: #333333;">咨询电话：</span>'+govWork.bs_bldh
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">咨询电话：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_bldh + '">' + govWork.bs_bldh + '</div></td>';
                } else if (BSInfoItem == 'bs_blsj') {
                    // td='<div title'+searchResult.govWork.bs_blsj+'><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[36]+'：</span>'+govWork.bs_blsj
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[36] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_blsj + '">' + govWork.bs_blsj + '</div></td>'
                } else if (BSInfoItem == 'bs_blsx') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[37]+'：</span>'+govWork.bs_blsx
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[37] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_blsx + '">' + govWork.bs_blsx + '</div></td>'
                } else if (BSInfoItem == 'bs_bltj') {
                    //td='<div title'+searchResult.govWork.bs_bltj+'><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[38]+'：</span>'+govWork.bs_bltj
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[38] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_bltj + '">' + govWork.bs_bltj + '</div></td>'
                } else if (BSInfoItem == 'bs_blyj') {
                    //td='<div title'+searchResult.govWork.bs_blyj+'><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[39]+'：</span>'+govWork.bs_blyj
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[39] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_blyj + '">' + govWork.bs_blyj + '</div></td>'
                } else if (BSInfoItem == 'bs_bsck') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[40]+'：</span>'+govWork.bs_bsck
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[40] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_bsck + '">' + govWork.bs_bsck + '</div></td>'
                } else if (BSInfoItem == 'bs_bz') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[42]+'：</span>'+govWork.bs_bz
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[42] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_bz + '">' + govWork.bs_bz + '</div></td>'
                } else if (BSInfoItem == 'bs_cjwtjd') {
                    //td='<div title'+searchResult.govWork.bs_cjwtjd+'><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[43]+'：</span>'+govWork.bs_ckbllc
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[43] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_ckbllc + '">' + govWork.bs_ckbllc + '</div></td>'
                } else if (BSInfoItem == 'bs_ckbllc') {
                    //td='<div title'+searchResult.govWork.bs_ckbllc+'><span style="font-weight: bold;color: #333;">'+conditionArrayResult[44]+'：</span>'+govWork.bs_ckbllc
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[44] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_ckbllc + '">' + govWork.bs_ckbllc + '</div></td>'
                } else if (BSInfoItem == 'bs_cnqx') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[45]+'：</span>'+govWork.bs_cnqx
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[45] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_cnqx + '">' + govWork.bs_cnqx + '</div></td>'
                } else if (BSInfoItem == 'bs_fdqx') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[46]+'：</span>'+govWork.bs_fdqx
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[46] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_fdqx + '">' + govWork.bs_fdqx + '</div></td>'
                } else if (BSInfoItem == 'bs_fjmc') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[47]+'：</span>'+govWork.bs_fjmc
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[47] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_fjmc + '">' + govWork.bs_fjmc + '</div></td>'
                } else if (BSInfoItem == 'bs_sfbz') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[48]+'：</span>'+govWork.bs_sfbz
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[37] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_sfbz + '">' + govWork.bs_sfbz + '</div></td>'
                } else if (BSInfoItem == 'bs_sfnr') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[49]+'：</span>'+govWork.bs_sfnr
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[49] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_sfnr + '">' + govWork.bs_sfnr + '</div></td>'
                } else if (BSInfoItem == 'bs_sfyj') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[50]+'：</span>'+govWork.bs_sfyj
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[50] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_sfyj + '">' + govWork.bs_sfyj + '</div></td>'
                } else if (BSInfoItem == 'bs_slfs') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[51]+'：</span>'+govWork.bs_slfs
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[51] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_slfs + '">' + govWork.bs_slfs + '</div></td>'
                } else if (BSInfoItem == 'bs_sxcl') {
                    //td='<div><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[53]+'：</span>'+govWork.bs_sxcl
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[53] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_sxcl + '">' + govWork.bs_sxcl + '</div></td>'
                } else if (BSInfoItem == 'bs_wsbllc') {
                    //td='<div title'+searchResult.govWork.bs_wsbllc+'><span style="font-weight: bold;color: #333333;">'+conditionArrayResult[55]+'：</span>'+govWork.bs_wsbllc
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">' + conditionArrayResult[55] + '：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_wsbllc + '">' + govWork.bs_wsbllc + '</div></td>'
                } else if (BSInfoItem == 'bs_bwrul') {
                    //td='<div><span style="font-weight: bold;color: #333333;">机构名称：</span>'+govWork.bs_bwrul
                    td = '<td ' + style + '><div><span style="font-weight: bold;color: #333333;">机构名称：</span></div></td><td><div style="cursor: pointer" title="' + govWork.bs_bwrul + '">' + govWork.bs_bwrul + '</div></td>'
                }
                html += td;
                /*if(td!=''){
                    if(j==0){
                        html+=td1+td+'</div></td>';
                    }else {
                        html+=td2+td+'</div></td>';
                    }
                }*/
            }
        }
        html += '</tr>'
    }
    html += ' </table>';
    return html;
}

/**
 * 办事数据  单列
 * @param
 */
function getServiceTemplate1(data, searchResult) {
    var html = ' <table class="tableBoxBS">';
    var bsTemplates = data.bsTemplates;
    var siteCode = data.siteCode;
    for (var i = 0; i < bsTemplates.length; i++) {
        html += ' <tr>'
        BSInfoItem = bsTemplates[i];
        if (stringNotEmpty(searchResult.govWork.bs_result) && BSInfoItem == 'bs_result') {
            html += ' <td class="tdTit">审批结果</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_result + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_bldz) && BSInfoItem == 'bs_bldz') {
            html += ' <td class="tdTit">办理地址</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_bldz + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.abstracts) && BSInfoItem == 'abstracts') {
            html += ' <td class="tdTit">摘要</td>\n' +
                '   <td class="color6">' + searchResult.govWork.abstracts + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_type) && BSInfoItem == 'bs_type') {
            html += ' <td class="tdTit">事项类别</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_type + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_bldx) && BSInfoItem == 'bs_bldx') {
            html += ' <td class="tdTit">办理对象</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_bldx + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_sljg) && BSInfoItem == 'bs_sljg') {
            html += ' <td class="tdTit">受理机构</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_sljg + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_level) && BSInfoItem == 'bs_level') {
            html += ' <td class="tdTit">所属地市州</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_level + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_zgbm) && BSInfoItem == 'bs_zgbm') {
            if (siteCode == "3405000046") {
                html += ' <td class="tdTit">所属部门</td>\n' +
                    '   <td class="color6">' + searchResult.govWork.bs_zgbm + '</td>'
            } else {
                html += ' <td class="tdTit">决定机构</td>\n' +
                    '   <td class="color6">' + searchResult.govWork.bs_zgbm + '</td>'
            }
        } else if (stringNotEmpty(searchResult.govWork.bs_bldh) && BSInfoItem == 'bs_bldh') {
            html += ' <td class="tdTit">咨询电话</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_bldh + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_blsj) && BSInfoItem == 'bs_blsj') {
            html += ' <td class="tdTit">' + conditionArrayResult[36] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_blsj + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_blsx) && BSInfoItem == 'bs_blsx') {
            html += ' <td class="tdTit">' + conditionArrayResult[37] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_blsx + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_bltj) && BSInfoItem == 'bs_bltj') {
            html += ' <td class="tdTit">' + conditionArrayResult[38] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_bltj + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_blyj) && BSInfoItem == 'bs_blyj') {
            html += ' <td class="tdTit">' + conditionArrayResult[39] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_blyj + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_bsck) && BSInfoItem == 'bs_bsck') {
            html += ' <td class="tdTit">' + conditionArrayResult[40] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_bsck + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_bz) && BSInfoItem == 'bs_bz') {
            html += ' <td class="tdTit">' + conditionArrayResult[42] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_bz + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_cjwtjd) && BSInfoItem == 'bs_cjwtjd') {
            html += ' <td class="tdTit">' + conditionArrayResult[43] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_cjwtjd + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_ckbllc) && BSInfoItem == 'bs_ckbllc') {
            html += ' <td class="tdTit">' + conditionArrayResult[44] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_ckbllc + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_cnqx) && BSInfoItem == 'bs_cnqx') {
            html += ' <td class="tdTit">' + conditionArrayResult[45] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_cnqx + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_fdqx) && BSInfoItem == 'bs_fdqx') {
            html += ' <td class="tdTit">' + conditionArrayResult[46] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_fdqx + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_fjmc) && BSInfoItem == 'bs_fjmc') {
            html += ' <td class="tdTit">' + conditionArrayResult[47] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_fjmc + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_sfbz) && BSInfoItem == 'bs_sfbz') {
            html += ' <td class="tdTit">' + conditionArrayResult[48] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_sfbz + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_sfnr) && BSInfoItem == 'bs_sfnr') {
            html += ' <td class="tdTit">' + conditionArrayResult[49] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_sfnr + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_sfyj) && BSInfoItem == 'bs_sfyj') {
            html += ' <td class="tdTit">' + conditionArrayResult[50] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_sfyj + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_slfs) && BSInfoItem == 'bs_slfs') {
            html += ' <td class="tdTit">' + conditionArrayResult[51] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_slfs + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_sxcl) && BSInfoItem == 'bs_sxcl') {
            html += ' <td class="tdTit">' + conditionArrayResult[53] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_sxcl + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_wsbllc) && BSInfoItem == 'bs_wsbllc') {
            html += ' <td class="tdTit">' + conditionArrayResult[56] + '</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_wsbllc + '</td>'
        } else if (stringNotEmpty(searchResult.govWork.bs_bwrul) && BSInfoItem == 'bs_bwrul') {
            html += ' <td class="tdTit">机构名称</td>\n' +
                '   <td class="color6">' + searchResult.govWork.bs_bwrul + '</td>'
        }
        html += '</tr>'
    }
    html += '</table>';
    return html;
}

/**
 * 政策文件
 * @param
 */
function getGovDocHtml(searchResult) {
    var govDocHtml = ' <table class="listTable">';
    if (stringNotEmpty(searchResult.indexno) || stringNotEmpty(searchResult.pubDate)) {
        govDocHtml += '<tr>';
        var indexno = stringNotEmpty(searchResult.indexno) && searchResult.indexno != 'null' ? searchResult.indexno : '';
        govDocHtml += '<td width="50%"><span style="font-weight: bold;">索引号：</span>\n' +
            '              <span class="color555">' + indexno + '</span>\n' +
            '         </td>'

        var pubDate = stringNotEmpty(searchResult.pubDate) && searchResult.pubDate != 'null' && searchResult.pubDate.length > 10 ? searchResult.pubDate.substring(0, 10) : '';
        govDocHtml += '<td width="50%"><span style="font-weight: bold;">发布时间：</span>\n' +
            '              <span class="color555">' + pubDate + '</span>\n' +
            '         </td>';
        govDocHtml += '</tr>';
    }
    govDocHtml += '<tr>';
    var docNum = searchResult.govDoc.docNum != 'null' ? searchResult.govDoc.docNum : '';
    govDocHtml += '<td width="50%"><span style="font-weight: bold;">文号：</span>\n' +
        '              <span class="color555">' + docNum + '</span>\n' +
        '         </td>'

    var pubName = stringNotEmpty(searchResult.pubName) && searchResult.pubName != 'null' ? searchResult.pubName : '';
    govDocHtml += '<td width="50%"><span style="font-weight: bold;">发布机构：</span>\n' +
        '              <span class="color555">' + pubName + '</span>\n' +
        '         </td>';
    govDocHtml += '</tr>';
    if (stringNotEmpty(searchResult.abstracts)) {
        govDocHtml += ' <tr><td colspan="2">\n' +
            '                 <div class="introTd summaryFont"><span style="font-weight: bold;">摘要：</span><span class="color555">' + searchResult.abstracts.trim() + '</span></div>\n' +
            '         </td></tr>'
    }
    govDocHtml += '</table >';
    return govDocHtml;

}

/**
 * 附件展示
 * @param
 */
function getAppendixHtml(fileType, appendixs) {

    var appendixHtml = '<div style="width: 586px;margin-top: 10px;text-align: left;" >';
    var srcImg = '';
    var appendixUrl = '';
    var appendixName = '';
    var appendix1 = {};

    if (fileType == '' || fileType == '0') {
        appendix1 = appendixs[0];

    } else {
        for (var j = 0; j < appendixs.length; j++) {

            var exitId = 0;
            var appendix = appendixs[j];
            if ((appendix.appendixType == 'docx' || appendix.appendixType == 'doc') && exitId == '0' && fileType == '1') {
                appendix1 = appendix;
                exitId = 1;
            }
            if (appendix.appendixType == 'ppt' && exitId == '0' && fileType == '2') {
                appendix1 = appendix;
                exitId = 1;
            }
            if (appendix.appendixType == 'pdf' && exitId == '0' && fileType == '3') {
                appendix1 = appendix;
                exitId = 1;
            }
            if ((appendix.appendixType == 'xls' || appendix.appendixType == 'xlsx') && exitId == '0' && fileType == '4') {
                appendix1 = appendix;
                exitId = 1;
            }
            if (appendix.appendixType == 'text' && exitId == '0' && fileType == '5') {
                appendix1 = appendix;
                exitId = 1;
            }
            if ((appendix.appendixType == 'zip' || appendix.appendixType == 'rar') && exitId == '0' && fileType == '6') {
                appendix1 = appendix;
                exitId = 1;
            }
        }
    }
    if (stringNotEmpty(appendix1)) {
        srcImg = getAppendixImg(appendix1.appendixType);
        appendixName = appendix1.appendixName;
        appendixUrl = appendix1.appendixUrl;
    }
    if (srcImg != '') {
        appendixHtml += ' <img style="vertical-align: top" src=' + srcImg + '>' +
            '   <a class="fileomission" href=' + appendixUrl + '>' + appendixName + '</a>';
    }

    appendixHtml += '</div>';
    return appendixHtml;
}

/**
 * 附件展示图标
 * @param
 */
function getAppendixImg(fileTyp) {
    var prefix = '../static/images/fileType/';
    switch (fileTyp) {
        case 'docx':
            return prefix + 'smalldoc.png';
        case 'doc':
            return prefix + 'smalldoc.png';
        case 'pdf':
            return prefix + 'smallpdf.png';
        case 'ppt':
            return prefix + 'smallppt.png';
        case 'txt':
            return prefix + 'smalltxt.png';
        case 'xlsx':
            return prefix + 'smallxls.png';
        case 'xls':
            return prefix + 'smallxls.png';
        case 'zip':
            return prefix + 'smallrar.png';
        case 'rar':
            return prefix + 'smallrar.png';
        default:
            return '';

    }


}

/**
 * 地理名片
 * @param locationCardTemplate
 */
function locationCard(locationCardTemplate) {
    var html = '<div class="fl ldrImgBox" style="width: 150px">';
    if (stringNotEmpty(locationCardTemplate.url)) {
        html += '<a href=' + locationCardTemplate.url + ' target="_blank"><img src=' + locationCardTemplate.imageUrl + '></a>';
    } else {
        html += '<img src=' + locationCardTemplate.imageUrl + '>';
    }
    html += ' </div>';
    $("#locationCard").append(html);
    html = '<div class="ldrInfoBox">\n' +
        '      <div class="ldrzw" style="text-align:left"><span style="color:#d60052">' + locationCardTemplate.locationName + '</span></div>\n' +
        '                <div class="ldwjj" style="text-align:left">\n' +
        '                       <div style="float:left">简介：</div>';
    if (stringNotEmpty(locationCardTemplate.locationRemark)) {
        html += '<div id="locationRemarkTemp" style="display: none"> ' + locationCardTemplate.locationRemark + '</div>';
        if (locationCardTemplate.locationRemark.length > 130) {
            html += '<div id="locationRemark" style=""> ' + locationCardTemplate.locationRemark.substring(0, 130) + '</div>\n' +
                '        <div style=" float: right;" id="showMore"><a style="cursor: pointer;color: blue" onclick="showMoreInfo(this)">更多>></a></div>'
        } else {
            html += '<div id="locationRemark" style=""> ' + locationCardTemplate.locationRemark + '</div>'
        }
    } else {
        html += ' 无介绍.';

    }
    html += '</div></div>';
    $("#locationCard").append(html);
    $("#locationCard").css("display", "block");
}

function showMoreInfo() {
    $("#showMore").hide();
    $("#locationRemark").html($("#locationRemarkTemp").html());
}

/**
 * 单个领导人
 * @param searchResultAll
 */
function searchLeader(searchResultAll) {
    var leader = searchResultAll.searchLeader;

    if (stringNotEmpty(leader.image_url)) {
        $(".ldrImgBox").show();
        $(".singLeader .ldrImgBox").html("<a href=" + leader.url + " target=\"_blank\"><img src=" + leader.image_url + "></a>")
    } else {
        $(".ldrImgBox").css("display", "none");
    }
    $(".singLeader .ldrzw").html("<span style='cursor: pointer' onclick='showLeaderInfo(\"" + leader.url + "\")'>" + leader.leadername + "</span>" + leader.job);
    if (stringNotEmpty(leader.content)) {
        $(".singLeader .ldwjj").html("简介：" + leader.content);
    }
    if (stringNotEmpty(leader.work)) {
        $(".singLeader .ldrgzfg").html("工作分工：" + leader.work);
    }
    for (var i = 0; i < searchResultAll.newsInfo.length; i++) {
        var newsInfo = searchResultAll.newsInfo[i];
        $(".ldNewsInfo .zwfwTabListCon ol").append(" <li class=\"clearfix\"><a href=" + newsInfo.url + " class=\"fl newInfoFont permitR\"\n" +
            "                                                                   target=\"_blank\" data=" + newsInfo.label + ">" + newsInfo.title + "</a>\n" +
            "                                                                <span class=\"fr newInfoFont\">" + newsInfo.pubDate.substring(0, 10) + "</span>\n" +
            "                                                            </li>");
    }

    $(".singLeader").css("display", "block");
    $(".ldNewsInfo").css("display", "block");
}

/**
 * 多个领导人
 * @param searchResultAll
 */
function searchLeaderMore(searchResultAll) {
    if (stringNotEmpty(searchResultAll.searchProposal)) {
        $(".ldrzd .leaderWord h1").text(searchResultAll.searchProposal);
    } else {
        $(".ldrzd .leaderWord h1").text(allSearchWord);
    }
    for (var i = 0; i < searchResultAll.searchLeaderMore.length; i++) {
        var leader = searchResultAll.searchLeaderMore[i];
        var a = "";
        if (stringNotEmpty(leader.url)) {
            a = "<a title=" + leader.leadername + " href=" + leader.url + " target=\"_blank\">";
        } else {
            a = "<a href=\"javascript:void(0)\">";
        }
        var li = "<li>" +
            "       <div class=\"personAvatar\">" + a + "<img src=" + leader.image_url + "></a></div>" +
            "       <div class=\"personName\">" + a + leader.leadername + "</a></div></li>";
        $(".ldrzd ul").append(li);
    }
    $(".ldrzd").css("display", "block");
}

/**
 * 专题置顶
 */
function thematic(thematic) {
    //前面多放一张图片
    if (stringNotEmpty(thematic.imageUrlThird)) {
        $(".ztzdBox .ztzdPicBox ul").append("<li><a href=" + thematic.imageHrefThird + " target=\"_blank\"><img src=" + thematic.imageUrlThird + "></a></li>");
    } else if (stringNotEmpty(thematic.imageUrlSecond)) {
        $(".ztzdBox .ztzdPicBox ul").append("<li><a href=" + thematic.imageHrefSecond + " target=\"_blank\"><img src=" + thematic.imageUrlSecond + "></a></li>");
    }

    if (stringNotEmpty(thematic.imageUrl)) {
        $(".ztzdBox .ztzdPicBox ul").append("<li><a href=" + thematic.imageHref + " target=\"_blank\"><img src=" + thematic.imageUrl + "></a></li>")
        $(".ztzdBox .ztzdPicBox ol").append("<li class=\"on\"></li>");

    }
    if (stringNotEmpty(thematic.imageUrlSecond)) {
        $(".ztzdBox .ztzdPicBox ul").append("<li><a href=" + thematic.imageHrefSecond + " target=\"_blank\"><img src=" + thematic.imageUrlSecond + "></a></li>");
        $(".ztzdBox .ztzdPicBox ol").append("<li></li>");
    }
    if (stringNotEmpty(thematic.imageUrlThird)) {
        $(".ztzdBox .ztzdPicBox ul").append("<li><a href=" + thematic.imageHrefThird + " target=\"_blank\"><img src=" + thematic.imageUrlThird + "></a></li>");
        $(".ztzdBox .ztzdPicBox ol").append("<li></li>");
    }
    //后面多放一张图片，显示移动按钮
    if (stringNotEmpty(thematic.imageUrlSecond)) {
        $(".ztzdBox .ztzdPicBox ul").append("<li><a href=" + thematic.imageHref + " target=\"_blank\"><img src=" + thematic.imageUrl + "></a></li>");
        $(".ztzdBox .slide").css("display", "block");
    }
    //文章链接
    var contentList = thematic.content.split("\n");
	if(contentList==''){
		$(".ztzdBox .ztList").hide();
		$(".ztzdBox h1").show();
		
		$('.ztzdPicBox').addClass('ztzdPicBoxnotext');
	}else{
		$(".ztzdBox .ztList").show();
		$(".ztzdBox h1").hide();
		$('.ztzdPicBox').removeClass('ztzdPicBoxnotext');
	}
    if (contentList.length > 10) {
        contentList = contentList.slice(0, 10)
    }
    for (var i = 0; i < contentList.length; i += 2) {
        $(".ztzdBox .ztList ul").append("<li><a href=" + contentList[i + 1] + " target=\"_blank\"><i></i>" + contentList[i] + "</a></li>");
    }
    $(".ztzdBox").css("display", "block");
    thematictemplate();
}

/**
 * 专题置顶label
 * @param thematicLabels
 */
function thematicLabels(thematicLabels) {
    var index = 0;
    Object.keys(thematicLabels).forEach(function (key) {
        $(".ztzdLabel .zwfwTabTit ul").append("<li data=" + index + " id='ztmb_" + index + "'><a href=\"javascript:;\" title=" + key + ">" + key + "<span class=\"bomRedLine\"></span></a></li>");

        var html = "<div class=\"zwfwTabListCon tabVersionBox ztmb_" + index + "\"><ol>";
        for (var i = 0; i < thematicLabels[key].length; i++) {
            var thematicLabel = thematicLabels[key][i];
            html += "<li class=\"clearfix\"><a href=" + thematicLabel.url + " target=\"_blank\"><span></span>" + thematicLabel.title + "</a><b>" + thematicLabel.pubDate.substring(0, 10) + "</b></li>";
        }
        html += "</ol></div>"
        $(".ztzdLabel .zwfwTabAllCon").append(html);
        index++;
    });
    $(".ztzdLabel .zwfwTabAllCon .zwfwTabListCon").eq(0).css("display", "block");
    $(".ztzdLabel .zwfwTabTit ul li").eq(0).addClass("active");

    $(".ztzdLabel").css("display", "block")
}

/**
 * 相关标题和内容
 * @param
 */
function relateTitleContents(titleContents) {
    console.log(titleContents);
    for (var i = 0; i < titleContents.length; i++) {
        var titleContent = titleContents[i];
        var html = "<div class=\"zwfwVertical\">\n" +
            "          <div class=\"zwfwVerTit clearfix\">\n" +
            "               <b class=\"line fl\"></b>\n" +
            "               <span class=\"tit fl\">" + titleContent.title + "</span>\n" +
            "           </div>";
        var contentList = titleContent.content.split("\n");
        console.log(contentList.length);
        if (contentList[contentList.length - 1] == "") {
            contentList = contentList.slice(0, contentList.length - 1);
        }
        var contentListLen = contentList.length;
        if (contentList.length > 9) {
            contentListLen = 9;
        }
        console.log("len=" + contentListLen);
        if (contentListLen > 0) {
            html += ' <div class="zwfwTabListCon">\n' +
                '               <ol>';
            for (var j = 0; j < contentListLen; j += 2) {
                html += '<li class="clearfix">\n' +
                    '       <a href=' + contentList[j + 1] + ' target="_blank"><attr></attr>' + contentList[j] + '</a>\n' +
                    '  </li>';
            }
            html += '</ol></div>';
        }
        html += '</div>';
        $("#relateTitleContents").append(html);
    }


}

/**
 * 政务服务直达-tab切换版本
 * @param
 */
function zwzdTab(govTemplateLabels) {
    var index = 0;
    Object.keys(govTemplateLabels).forEach(function (key) {
        $("#zwzdTab .zwfwTabTit ul").append("<li id=\"govTemplatesTab" + index + "\"><a href=\"javascript:;\" >" + key + "</a></li>");
        var html = "<div class=\"zwfwTabListCon tabVersion govTemplatesTab" + index + "\"><ol>";
        for (var i = 0; i < govTemplateLabels[key].length; i++) {
            var govTemplate = govTemplateLabels[key][i];
            if (i < 5) {
                html += '<li><a href=' + govTemplate.url + ' target="_blank"><attr></attr>' + govTemplate.title + '</a><b>' + govTemplate.pubDate.substring(0, 10) + '</b></li>'
            } else {
                html += '<li class="govTemplate' + index + '\" style="display: none;"><a href=' + govTemplate.url + ' target="_blank"><attr></attr>' + govTemplate.title + '</a><b>' + govTemplate.pubDate.substring(0, 10) + '</b></li>'
            }
        }
        html += "</ol>";
        if (govTemplateLabels[key].length > 5) {
            html += '<div class="showHideArrow">\n' +
                '      <a href="javascript:;" onclick="govTemplateOnclick(this,' + index + ')" >展开<i class="icon-arror icon-show"></i></a>\n' +
                '  </div>'
        }
        html += "</div>";
        $("#zwzdTab  .zwfwTabAllCon").append(html);
        index++;
    })
    $("#zwzdTab  .zwfwTabAllCon .zwfwTabListCon").eq(0).css("display", "block");
    $("#zwzdTab  .zwfwTabTit ul li").eq(0).addClass("active");

    $("#zwzdTab").css("display", "block")
}

/**
 * 政务服务直达-竖版
 * @param
 */
function zwzd(govTemplateLabels) {
    var index = 0;
    Object.keys(govTemplateLabels).forEach(function (key) {
        var html = "<div class=\"zwfwVertical\">\n" +
            "           <div class=\"zwfwVerTit clearfix\">\n" +
            "                <b class=\"line fl\"></b>\n" +
            "                <span class=\"tit fl\">" + key + "</span>";
        if (govTemplateLabels[key].length > 5) {
            html += '<div class="showHideArrow fr">\n' +
                '         <a href="javascript:;" onclick="govTemplateOnclick(this,' + index + ')" >展开<i class="icon-arror icon-show"></i></a>\n' +
                '  </div>'
        }
        html += ' </div>\n' +
            '         <div class="zwfwTabListCon">\n' +
            '             <ol>';
        for (var i = 0; i < govTemplateLabels[key].length; i++) {
            var govTemplate = govTemplateLabels[key][i];
            if (i < 5) {
                html += '<li class="clearfix"><a href=' + govTemplate.url + ' target="_blank"><attr></attr>' + govTemplate.title + '</a><b>' + govTemplate.pubDate.substring(0, 10) + '</b></li>'
            } else {
                html += '<li class="clearfix govTemplate' + index + '\" style="display: none;"><a href=' + govTemplate.url + ' target="_blank"><attr></attr>' + govTemplate.title + '</a><b>' + govTemplate.pubDate.substring(0, 10) + '</b></li>'
            }
        }
        html += '</ol>\n' +
            '  </div>\n' +
            '  </div>'
        $("#zwzd").append(html);
        index++;
    })
    $("#zwzd").css("display", "block");
}


/**
 * 置顶稿件
 * @param
 */
function preArticle(preArticleList) {
    var html = "<div class=\"zwfwVertical\">\n" +
        "           <div class=\"zwfwVerTit clearfix\">\n" +
        "                <b class=\"line fl\"></b>\n" +
        "                <span class=\"tit fl\">置顶搜索结果</span>";

    html += ' </div>\n' +
        '         <div class="zwfwTabListCon">\n' +
        '             <ol>';

    for (var i = 0; i < preArticleList.length; i++) {
        var obj = preArticleList[i];
        html += '<li class="clearfix govTemplate"><a href=' + obj.url + ' target="_blank"><attr></attr>' + obj.title + '</a><b>' + obj.pubDate.substring(0, 10) + '</b></li>'
    }
    html += '</ol>\n' +
        '  </div>\n' +
        '  </div>'
    $("#preArticle").append(html);
    $("#preArticle").css("display", "block");
}

/**
 * 最新消息
 * @param
 */
function newsInfo(newsInfos) {
    var html = '';
    if (siteCode == "5116000002") {
        html += '<h1 style="color: black">广安市人民政府门户网站：';
    } else {
        html += ' <h1>'
    }
    if (stringNotEmpty(searchResultAll.searchProposal)) {
        html += '<span>' + searchResultAll.searchProposal + '</span>';
    } else {
        var word = allSearchWord.replace("@", "").replace("\\\\", "");
        html += '<span>' + word + '</span>';
    }
    html += conditionArrayResult[29] + '</h1>'
    if (siteCode == "5116000002") {
        html += ' <div class="infoList" style="background-color: white;"><ul>';
    } else {
        html += ' <div class="infoList"><ul>';
    }
    for (var i = 0; i < newsInfos.length; i++) {
        var newsInfo = newsInfos[i];
        html += ' <li class="clearfix">\n' +
            '        <a href=' + newsInfo.url + ' class="fl newInfoFont permitR" target="_blank" data=' + newsInfo.label;
        if (siteCode == "5116000002") {
            html += '\" style="margin-top: 5px;color:' + searchStyle.color + ';font-weight: bold" ';
        }

        html += '>' + newsInfo.title + '</a>\n' +
            '        <span class="fr newInfoFont"> ' + newsInfo.pubDate.substring(0, 10) + '</span>\n' +
            '    </li>'
        if (siteCode == "5116000002") {
            html += ' <li class="clearfixs" style="background-color: white;margin-bottom: 8px;">\n' +
                '       <span class="newsInfocontent" style="white-space: nowrap;overflow: hidden;height:20px;display:block;-webkit-box-orient: vertical;font-size: 14px;text-overflow: ellipsis;width: 565px;margin-top: 5px;"> ' + newsInfo.content + ' </span>\n' +
                '   </li>'
        }
    }
    html += ' </ul></div>';
    $(".newsInfo").append(html)
    $(".newsInfo").css("display", "block");
}

/**
 * 底部推荐词
 * @param recommendWord
 */
function recommendWord(recommendWords) {
    var len = recommendWords.length;
    if (len > 9) {
        len = 9;
    }

    if (language == 2) {
        //英文站点
        $(".relatedSearch h1").text("Related Searchs")
    } else {
        if (siteCode == "3205000002") {
            $(".relatedSearch h1").text("关联关键词推荐")
        }
    }

    for (var i = 0; i < len; i++) {
        var word = recommendWords[i];
        if (word && word.length > 12) {
            word = word.substring(0, 12) + "...";
        }
        var li = " <li><a href=\"javascript:;\" title=" + recommendWords[i] + " id=" + recommendWords[i] + ">" + word + "</a></li>";
        $("#relatedSearch").append(li);
    }
    $(".relatedSearch").css("display", "block");
}

/**
 * 右侧相关领导
 * @param data
 */
function relateLeaders(data) {
    for (var i = 0; i < data.leaderGroupsInfo.length; i++) {
        var leaderGroups = data.leaderGroupsInfo[i];
        Object.keys(searchResultAll.searchLeaders).forEach(function (key) {
            var searchLeadersInfo = searchResultAll.searchLeaders[key];
            if (key == leaderGroups && stringNotEmpty(searchLeadersInfo)) {
                var html = '<div class="relatedPerson">';
                if (key == 'NOT_GROUP') {
                    html += "<h1>相关领导";
                } else {
                    html += '<h1>' + key;
                }
                if (searchLeadersInfo.length > 4) {
                    html += '<a class="showHide fr" href="javascript:void(0)" id="relateLeader" onclick="showLearderPic(this)"><span data="0">展开</span><i></i></a>'
                }
                html += ' </h1><ul>';
                for (var j = 0; j < searchLeadersInfo.length; j++) {
                    var searchLeaders = searchLeadersInfo[j];
                    if (j < 4) {
                        html += '<li>';
                    } else {
                        html += '<li style="display: none" class="moreLeaderPic">';
                    }
                    html += '<div class="personAvatar">\n' +
                        '        <a href="javascript:;" title='+searchLeaders.leadername +' id=' + searchLeaders.leadername + '>' +
                        '           <img src=' + searchLeaders.image_url + '>' +
                        '        </a>\n' +
                        '  </div>\n' +
                        '  <div class="personName">' +
                        '       <a href="javascript:;"  title='+searchLeaders.leadername +' id=' + searchLeaders.leadername + '>' + searchLeaders.leadername + '</a>\n' +
                        '  </div></li>'

                }
                html += ' </ul><div style="clear: both"></div></div>';

                $("#rightLeader").append(html)
            }
        })

    }
    $("#rightLeader").css("display", "block");
}

/**
 * 普通样式站群
 * @param data
 */
function siteGroup(data) {

    $("#statisticsInfo").append('<h1>' + searchStyle.groupName + '</h1>');
    var html = '<div class="clearfix">';
    for (var i = 0; i < data.sonSites.length; i++) {
        var sonSites = data.sonSites[i];
        if (stringNotEmpty(sonSites.infosList)) {
            html += '<div class="sonSites">\n' +
                '    <div>' + sonSites.name;
            if (sonSites.infosList.length > 10) {
                html += '<a class="showHide fr" href="javascript:void(0)" id="relateSonSites' + (i + 1) + '\" onclick="showSonSites(' + (i + 1) + ')">' +
                    '<span id="showSonSites' + (i + 1) + '\" style="font-weight:normal" data="0">' + conditionArrayResult[61] + '</span><i></i></a>'
            }
            html += ' </div>\n' +
                '      <ul class="clearfix">'
            for (var j = 0; j < sonSites.infosList.length; j++) {
                var infosList = sonSites.infosList[j];
                if (j < 10) {
                    if (stringNotEmpty(sonSiteCode) && sonSiteCode == infosList.sonSite) {
                        html += '<li style="background-color: #eee;font-weight:bold;">'
                    } else {
                        html += '<li>'
                    }
                } else {
                    if (stringNotEmpty(sonSiteCode) && sonSiteCode == infosList.sonSite) {
                        html += '<li  class="hideSonSite' + (i + 1) + '\" style="display: none;background-color: #eee;font-weight:bold;">'
                    } else {
                        html += '<li class="hideSonSite' + (i + 1) + '" style="display: none;">'
                    }
                }
                html += ' <a onclick="searchProcess(\'\', ' + data.checkHandle + ', \'\', \'\', \'\',\'' + infosList.sonSite + '\')" id=' + infosList.sonSite + ' style="color:#333">' + infosList.sonSiteName;
                var countFlag = true;
                if (searchResultAll.siteGroupArray) {
                    for (var k = 0; k < searchResultAll.siteGroupArray.length; k++) {
                        var siteNameObject = searchResultAll.siteGroupArray[k];
                        if (siteNameObject.key == infosList.sonSite) {
                            html += '(' + siteNameObject.doc_count + ')';
                            countFlag = false;
                        }
                    }
                }
                if (countFlag) {
                    html += '<span id="noData">(0)</span>';
                }
                html += '</a></li>';
            }
            html += ' </ul></div>';
        }
    }
    html += ' </div>';
    $("#statisticsInfo").append(html);
    $("#statisticsInfo").css("display", "block");
}


/**
 * 树状站群
 */
function siteGroup2() {
    $("#statisticsTree").append('<div class="listCon"><h1 style="font-size: 16px;color: #303030;margin: 12px 0 0px;">' + searchStyle.groupName + '</h1>' +
        '<div class="content_wrap">\n' +
        '      <div class="zTreeDemoBackground">\n' +
        '            <ul id="sonSiteTree" class="ztree"></ul>\n' +
        '      </div>\n' +
        ' </div>\n' +
        '</div>');

    $.ajax({
        url: "../static/js/common/sonSiteTree.js",
        async: false,
        dataType: "script",
        success: function () {
            //ok
        }
    });
}

/**
 * 筛选器站群展示
 * @param data
 */
function zz_list(zzsiteName,key,data){
	var nums=key;
	
	//console.log(zzsiteName.split(',').length);
	for (var a = 0; a < data.length; a++) {
		var zzsiteNames=zzsiteName.split(',');
		if(zzsiteNames.length>=2){
			for(var b = 0; b < zzsiteNames.length; b++) {
				//console.log(b);
				if(zzsiteNames[b]==data[a].key){
					nums+=data[a].doc_count;
					$('#'+zzsiteNames[b]).hide();
				}
			}
		}else{
			if(zzsiteName==data[a].key){
				nums+=data[a].doc_count;
				$('#'+zzsiteName).hide();
			}
		}
		
	}
	return nums;
}
function siteGroup3(data) {
    for (var i = 0; i < data.sonSitesCondition.length; i++) {
        var sonSite = data.sonSitesCondition[i];
        if (stringIsEmpty(sonSite.sonSiteName)) {
            continue;
        }
		
		var html = ' <div class="sortListCon">\n' +
            '                        <div class="bigTit fl"><img src="../static/images/bigTitImg.png" />' + sonSite.name + '</div>\n' +
            '                        <ul class="clearfix fl">';
        
        var sonSiteNames = sonSite.sonSiteName.split(',');
        if (sonSiteNames[sonSite.length - 1] == "") {
            sonSiteNames = sonSiteNames.splice(0, sonSiteNames.length - 1);
        }
        for (var j = 0; j < sonSiteNames.length; j++) {
            var sonSiteName = sonSiteNames[j];
            if (data.sonSiteCode == sonSite.sonSiteList[j]) {
                html += '<li class="active" >'
            } else {
                html += '<li>';
            }
            //马鞍山、宜春、阿坝州 站群数据处理
			//var saveList={
			////	'bm71010001':'N000018092,N000018093,N000018094,N000018095,N000018096',//北京	
			//}
			/*var saveList={
				'bm71010001':'N000018092,N000018093,N000018094,N000018095,N000018096',//北京
				'bm71020001':'N000018075,N000018076,N000018077,N000018078',//天津
				'bm71030012':'bm71030008,bm71030003,bm71030007,bm71030006,bm71030002,bm71030010,bm71030005,bm71030004,bm71030001,bm71030011,bm71030009',//河北
				'bm71040012':'bm71040003,bm71040011,bm71040002,bm71040008,bm71040005,bm71040010,bm71040006,bm71040004,bm71040009,bm71040013,bm71040007',//山西
				'bm71050013':'bm71050006,bm71050011,bm71050003,bm71050010,bm71050005,bm71050002,bm71050009,bm71050008,bm71050001,bm71050004,bm71050007,bm71050012',//内蒙古
				'bm71060014':'bm71060013,bm71060008,bm71060004,bm71060007,bm71060009,bm71060005,bm71060010,bm71060002,bm71060011,bm71060015,bm71060012,bm71060003,bm71060006,bm71060001',//辽宁
				'bm71070010':'bm71070002,bm71070005,bm71070006,bm71070009,bm71070008,bm71070004,bm71070007,bm71070001,bm71070003',//吉林
				'bm71080014':'bm71080001,bm71080008,bm71080011,bm71080006,bm71080010,bm71080007,bm71080002,bm71080004,bm71080005,bm71080009,bm71080013,bm71080003,bm71080012',//黑龙江
				'bm71090001':'bm71080001,bm71080008,bm71080011,bm71080006,bm71080010,bm71080007,bm71080002,bm71080004,bm71080005,bm71080009,bm71080013,bm71080003,bm71080012',//上海
				'bm71100005':'bm71100013,bm71100008,bm71100003,bm71100002,bm71100004,bm71100007,bm71100009,bm71100006,bm71100012,bm71100010,bm71100014,bm71100011,bm71100001',//江苏
				'bm71110011':'bm71110006,bm71110012,bm71110002,bm71110004,bm71110009,bm71110013,3308000026,bm71110001,bm71110007,bm71110003,bm71110005',//浙江
				'bm71120011':'bm71120016,bm71120014,bm71120009,bm71120013,bm71120005,bm71120017,bm71120004,bm71120015,bm71120007,bm71120012,bm71120008,bm71120010,bm71120002,bm71120006,bm71120001,bm71120003',//安徽
				'bm71130010':'bm71130005,bm71130006,bm71130009,bm71130002,bm71130001,bm71130003,bm71130004,bm71130007,bm71130008',//福建
				'bm71140012':'bm71140001,bm71140004,bm71140009,bm71140006,bm71140007,bm71140010,bm71140003,bm71140011,bm71140002,bm71140005,3608000012',//江西
				'bm71150001':'bm71150018,bm71150010,bm71150008,bm71150009,bm71150007,bm71150002,bm71150013,bm71150012,bm71150011,bm71150015,bm71150014,bm71150016,bm71150004,bm71150006,bm71150017,bm71150003',//山东
				'bm71160017':'bm71160007,bm71160011,bm71160013,bm71160015,bm71160016,bm71160014,bm71160004,bm71160005,bm71160008,bm71160002,bm71160001,bm71160012,bm71160003,bm71160009,,bm71160018,bm71160006,bm71160010',//河南
				'bm71170001':'bm71170004,bm71170006,bm71170008,bm71170011,bm71170005,bm71170007,bm71170002,bm71170012,bm71170013,bm71170014,bm71170003,bm71170009,bm71170010',//湖北
				'bm71180015':'bm71180002,bm71180003,bm71180013,bm71180004,bm71180007,bm71180010,bm71180008,bm71180011,bm71180005,bm71180009,bm71180012,bm71180014,bm71180006,bm71180001',//湖南
				'bm71190021':'bm71190016,bm71190013,bm71190022,bm71190008,bm71190019,bm71190009,bm71190006,bm71190007,bm71190002,bm71190014,bm71190015,bm71190017,bm71190011,bm71190010,bm71190001,bm71190005,bm71190018,bm71190012,bm71190004,bm71190003,bm71190020',//广东
				'bm71200015':'bm71200002,bm71200012,bm71200003,bm71200014,bm71200008,bm71200010,bm71200011,bm71200001,bm71200013,bm71200009,bm71200006,bm71200004,bm71200007,bm71200005',//广西
				'bm71210001':'bm71210002,bm71210003,bm71210004,bm71210005,bm71210006',//海南
				'bm71220001':'N000018085,N000018086,N000018087,N000018088,N000018089,N000018090,N000018091',//重庆
				'bm71230001':'bm71230002,bm71230021,bm71230012,bm71230017,bm71230009,bm71230013,bm71230022,bm71230014,bm71230005,bm71230020,bm71230004,bm71230015,bm71230010,bm71230011,bm71230016,bm71230008,bm71230019,bm71230007,bm71230006,bm71230018,bm71230003',//四川
				'bm71240001':'bm71240010,bm71240002,bm71240009,bm71240005,bm71240004,bm71240006,bm71240008,bm71240003,bm71240007',//贵州
				'bm71250017':'bm71250005,bm71250014,bm71250007,bm71250002,bm71250008,,bm71250001,bm71250010,bm71250006,bm71250011,bm71250013,bm71250004,bm71250003,bm71250009,bm71250015,bm71250012,bm71250016',//云南
				'bm71260002':'bm71260003,bm71260004,bm71260007,bm71260006,bm71260001,5424000005,bm71260008',//西藏
				'bm71270010':'bm71270001,bm71270003,bm71270002,bm71270007,bm71270011,bm71270004,bm71270008,bm71270005,bm71270009,bm71270006',//陕西
				'bm71280015':'bm71280005,bm71280011,bm71280010,bm71280002,bm71280007,bm71280008,bm71280003,bm71280013,bm71280001,bm71280009,bm71280006,bm71280014,bm71280012,bm71280004',//甘肃
				'bm71290009':'bm71290002,bm71290008,bm71290006,bm71290007,bm71290003,bm71290001,bm71290004,bm71290005',//青海
				'bm71300001':'bm71300004,bm71300006,bm71300005,bm71300002,bm71300003',//宁夏
				'bm71310015':'bm71310002,bm71310011,bm71310013,bm71310014,bm71310006,bm71310001,bm71310009,bm71310004,bm71310010,bm71310005,bm71310007,bm71310003,bm71310008,bm71310012',//新疆
			}*/
            if (siteCode == '3405000046' || siteCode == '3609000002' || siteCode == '5132000003'||siteCode == 'bm71000001') {
                let countSiteCode = "";
                //遍历data.searchResultAll.siteGroupArray取出siteCode=子站点的数据
                if (data.searchResultAll.siteGroupArray != undefined || data.searchResultAll.siteGroupArray != null) {
                    for (var k = 0; k < data.searchResultAll.siteGroupArray.length; k++) {
                        if (data.searchResultAll.siteGroupArray[k].siteName == sonSiteName) {
                            //countSiteCode = data.searchResultAll.siteGroupArray[k].doc_count;
							$.each(saveList,function(name,value){
								//console.log(name);
								
								if(data.searchResultAll.siteGroupArray[k].key==name){
								countSiteCode=zz_list(saveList[data.searchResultAll.siteGroupArray[k].key],data.searchResultAll.siteGroupArray[k].doc_count,data.searchResultAll.siteGroupArray)
								//if(name=='bm71060014'){console.log(countSiteCode)}
								
								}else if(data.searchResultAll.siteGroupArray[k].key=='bm71000001'||data.searchResultAll.siteGroupArray[k].key=='N000017854'){
									countSiteCode = data.searchResultAll.siteGroupArray[k].doc_count;
								}
							})
							
                            break;
                        }
                    }
                }
                if (sonSiteName != "") {
                    //当无数据,则给一个0
                    if (countSiteCode == "") {
                        countSiteCode = 0;
                    }
					var sonSiteCode='';
					$.each(saveList,function(name,value){
						
						if(sonSite.sonSiteList[j]==name){
							sonSiteCode=sonSite.sonSiteList[j]+','+value;
							//sonSiteCode=value;
							console.log(sonSiteCode);
						}else if(sonSite.sonSiteList[j]=='bm71000001'||sonSite.sonSiteList[j]=='N000017854'){
							sonSiteCode=sonSite.sonSiteList[j];
                            
						}
					})
					//console.log(sonSiteCode);
					//if(sonSite.sonSiteList[j]=='bm71060014'){console.log(countSiteCode)};
					html += '<a href="javascript:void(0);" id="'+ sonSite.sonSiteList[j] +'" onclick="searchProcess(\'\', ' + data.checkHandle + ', \'\', \'\', \'\',\'' + sonSiteCode + '\')" title=' + sonSiteName + '>' + sonSiteName;
					if (countSiteCode != 0) {
                        html += '<span style="color:red">(' + countSiteCode + ')</span>';
					}else {
						html += '<span>(' + countSiteCode + ')</span>';
					}
					

                    
                    html += '</a></li>';
                }
            } else {
                html += '<a href="javascript:void(0);"onclick="searchProcess(\'\', ' + data.checkHandle + ', \'\', \'\', \'\',' + sonSite.sonSiteList[j] + ')" title=' + sonSiteName + '>' + sonSiteName + '</a></li>';
            }
        }
        if ((pageWidth == 0 && sonSiteNames.length > 6) || (pageWidth != 0 && sonSiteNames.length > 5)) {
            html += ' </ul>\n' +
                '                        <div class="showHideList" onclick="moreSite(this)">\n' +
                '                            <span class="showHideWords fl" style="color: ' + searchStyle.color + '">更多</span>\n' +
                '                            <i class="icon-listArrow icon-listDownArrow "></i>\n' +
                '                        </div>\n' +
                '                    </div>';
        }
        $(".jiyuehua .shixianbumen").append(html);
		$(".jiyuehua .shixianbumen li").click(function(){
			$(this).addClass('action');
		})
		$.each(saveList,function( province,city){
			var citys=city.split(',');
			if(citys.length>=2){
				for(var b = 0; b < citys.length; b++) {
					$('#'+citys[b]).parent('li').hide();
				}
			}
		})
    }
    if (pageWidth == 0) {
        $(".jiyuehua").addClass("jiyuehua2")
    }
    $(".jiyuehua").css("display", "block");
    /*    $(".jiyuehua ul").each(function (i) {
        var obj = $(".jiyuehua ul")[i];

        console.log("dddd"+obj.scrollHeight+""+obj.clientHeight)
        if(obj.scrollHeight>obj.clientHeight){
            $(".jiyuehua .showHideList").eq(i).show();
        }
    })*/
}

//筛选更多
function moreSite(th) {
    var $th = $(th).find(".showHideWords");
    var txt = $th.html();
    if (txt == "更多") {
        $(th).siblings("ul").height("auto");
        $th.html("收起");
        $(th).find("i").removeClass("icon-listDownArrow");
        $(th).find("i").addClass("icon-listUpArrow");
    } else {
        $(th).siblings("ul").height("30");
        $th.html("更多");
        $(th).find("i").removeClass("icon-listUpArrow");
        $(th).find("i").addClass("icon-listDownArrow");
    }
}

/**
 * 智能推荐
 * @param intelligentRecommend
 */
function intelligentRecommend(intelligentRecommend) {
    //数组则直接遍历
    var html = "";
    if (Object.prototype.toString.call(intelligentRecommend) === "[object Array]") {
        html += '<div class="zntjList" id="zntjList"><h1>' + conditionArrayResult[60] + '</h1><ul>';
        for (var i = 0; i < intelligentRecommend.length; i++) {
            var relatedRecommendations = intelligentRecommend[i];
            html += '<li><a href=' + relatedRecommendations.url + ' target="_blank" class="permitR" title=' + relatedRecommendations.title.replaceAll("<br>", "") + '>' +
                '<i></i>' + relatedRecommendations.title.replaceAll("<br>", "") + '</a></li>';
        }
        html += '</ul></div>';
    } else {//对象则遍历每个分组
        Object.keys(intelligentRecommend).forEach(function (key) {
            var recommendlist = intelligentRecommend[key];
            html += '<div class="zntjList pubFH" id="zntjList">';
            html += '<h1 class="clearfix"><span class="fl">' + key + '</span>' +
                '<a class="showHide fr" href="javascript:void(0)" onclick="changeColumn(this)" id=' + key + ' >' +
                '<span>更多</span><i></i></a></h1><ul>';
            for (var i = 0; i < recommendlist.length; i++) {
                var recommend = recommendlist[i];
                html += '<li><a target="_blank" href=' + recommend.url + ' title=' + recommend.title.replaceAll("<br>", "") + '>' +
                    '<i></i>' + recommend.title.replaceAll("<br>", "") + '</a></li>';
            }
            html += '</ul></div>';
        })
    }
    $("#zntj").append(html);
    $("#zntj").css("display", "block");
}

/**
 * 热搜资源
 * @param hotArticleRange
 */
function hotArticleRange(hotArticleRange, language) {
    var len = hotArticleRange.length;

    if (siteCode == "5101900010") {  //成都高新
        if (len > 7) {
            len = 8;
        }
    } else {
        if (len > 9) {
            len = 10;
        }
    }

    var hotArticleH1 = "热搜资源";
    if (2 == language) {
        //英文站点
        hotArticleH1 = "Popular search resources";
    }
    $(".hotArticleRange h1").html(hotArticleH1);

    for (var i = 0; i < len; i++) {
        var hotArticle = hotArticleRange[i];
        var html = ' <li class="clearfix">';
        if (i < 3) {
            if (i == 0) {
                html += '<div style="background: #fc7a43" class="fl hot1 hotXuhao">';
            } else if (i == 1) {
                html += '<div style="background: #fdab4d" class="fl hot1 hotXuhao">';
            } else if (i == 2) {
                html += '<div style="background: #d5c39e" class="fl hot1 hotXuhao">';
            }
        } else {
            html += '<div style="background: #cccccc" class="fl hotXuhao">';
        }
        html += (i + 1) + ' </div>';
        html += '<div class="fl hotFile" style="cursor: pointer">\n' +
            '        <a target="_blank" href=' + hotArticle.key2 + ' title=' + hotArticle.key.replaceAll("<br>", "") + '>' + hotArticle.key.replaceAll("<br>", "") + '</a>' +
            '   </div> </li>';
        $(".hotArticleRange ul").append(html);
    }
    $(".hotArticleRange").css("display", "block");
}

/**
 * 热搜排行
 * @param hotWordsRange
 */
function hotWordsRange(hotWordsRange, language) {
    if (hotWordsRange.length > 9) {
        hotWordsRange = hotWordsRange.slice(0, 10)
    }

    var h1Text = "搜索排行";
    if (2 == language) {
        //英文站点
        h1Text = "Search ranking";
    }
    $(".hotWordsRange h1").html(h1Text);

    for (var i = 0; i < hotWordsRange.length; i++) {
        var hotWords = hotWordsRange[i];
        var html = ' <li class="clearfix">';
        if (i < 3) {
            html += '<div class="fl hot1 hotXuhao">';
        } else {
            html += '<div class="fl hotXuhao">';
        }
        html += (i + 1) + ' </div>';
        html += '<div class="fl hotFile" style="cursor: pointer"  id=' + hotWords + '>' + hotWords + '</div></li>';
        $(".hotWordsRange ul").append(html);
    }

    $(".hotWordsRange").css("display", "block");
}

/**
 * 右侧相关推荐渲染
 **/
function showRelateRecommend(relate) {
    /*var relate = '${relateRecommend}';*/

    if (stringNotEmpty(relate)) {
        var afterSlice = relate.split("</p>");
        if (afterSlice.length > 5) {
            $("#relateRecommends").show();
        }
        if (afterSlice.length >= 1) {
            var html = "";
            for (var i = 0; i < afterSlice.length - 1; i++) {
                if (afterSlice[i] != "" && afterSlice[i].indexOf("img") > 0) {
                    var showRecommendInfo = afterSlice[i].replace("<p>", "");
                    //var showRecommendInfo = afterSlice[i].replace(/<br>/g, "");
                    var showRecommendInfoSplic = showRecommendInfo.split(">");
                    var searchWord = $.trim(showRecommendInfoSplic[1].replace(/&nbsp;/g, ""));
                    if (i < 4) { // 索引小于4的图片展示
                        html = "<dl class=\"mar-right\">";
                        html += "<dt><a href=\"javascript:void(0)\" >" + showRecommendInfoSplic[0].replace("style", "") + ">" + "</a></dt>";

                        html += "<dd><a href=\"javascript:void(0)\" ><b>" + searchWord.replace(/<br/g, "") + "</b></a></dd></dl>";
                    } else { // 索引大于4的图片隐藏
                        html = "<dl class=\"mar-right moreRelateRecommendPic\" style=\"display: none;\">";
                        html += "<dt><a href=\"javascript:void(0)\" >" + showRecommendInfoSplic[0].replace("style", "") + ">" + "</a></dt>";

                        html += "<dd><a href=\"javascript:void(0)\" ><b>" + searchWord.replace(/<br/g, "") + "</b></a></dd></dl>";
                    }
                }
                $("#relateRecommend").append(html);
            }
            $("#relativeInfo").show();
        }
    } else {
        $("#relativeInfo").hide();
    }
}


/**
 * 相关业务系统
 */
function showRelateRecommend1(relatedService) {
    var text = "相关业务系统";
    if (2 == language) {
        text = "Related business systems";
    }

    if (searchResultAll.servicePosition == 0) {
        var html = '            <div class="aside fr" id="relatedServiceInfo" >\n' +
            '                <div class="title-info clearfix" >\n' +
            '                    <h1 style="font-size: 16px; padding-bottom: 10px;font-weight: bold;float: left;">' + text + '</h1>\n' +
            '                    <a href="javascript:void(0)" id="relateBusinessSystems"\n' +
            '                       onclick="showBusinessSystemInfo()"  style="display: none;">\n' +
            '                        <span id="showBusinessSystems" data="0">展开</span><i></i></a>\n' +
            '                </div>\n' +
            '                <ul class="unitlist clearfix" id="relateBusinessSystem" style="padding-bottom: 30px"></ul>\n' +
            '            </div>';
        $("#rightRelateInfo").append(html)
    } else {
        var html = '<div class="aside" id="relatedServiceInfo">\n' +
            '                            <div class="zwfwVerTit title-info clearfix" >\n' +
            '                                <b class="line fl"></b>\n' +
            '                                <span class="tit fl">' + text + '</span>\n' +
            '                            </div>\n' +
            '                            <ul class="unitlist clearfix" id="relateBusinessSystem" style="padding: 20px 0;"></ul>\n' +
            '                        </div>';
        $("#leftRelateInfo").append(html)
    }

    var afterSlice = relatedService.split("</p>");
    if (afterSlice.length > 5 && $("#relateBusinessSystems").length > 0) {
        $("#relateBusinessSystems").show();
    }
    if (afterSlice.length >= 1) {
        var html = "";
        for (var i = 0; i < afterSlice.length - 1; i++) {
            if (afterSlice[i] != "" && afterSlice[i].indexOf("img") > 0) {
                var showRecommendInfo = afterSlice[i].replace("<p>", "");
                var showRecommendInfoSplic = showRecommendInfo.split(">");
                var imgUrl = showRecommendInfoSplic[0].replace(" ", "").split("\"");
                if (afterSlice[i].indexOf("<a") >= 0) {
                    var aImg = showRecommendInfo.substring(afterSlice[i].indexOf("<a") - 3, afterSlice[i].indexOf("</a>") + 1);
                    var aArray = aImg.split(" ");
                }
                var aUrl = aArray[1].split("=\"");
                var ahref = aUrl[1].replace("\"", "");
                var aaurl = aArray[2].split(">");
                var titleTag = aaurl[1].replace(" ", "").replace("</a", "");
                if ($("#relateBusinessSystem").parents(".zwfwVertical").length > 0) {
                    html = "<li class=\"mar-right\" style=\"margin-bottom: 10px;\">";
                    html += "<a href=\"" + ahref + "\" title=\"" + ahref + "\" target=\"_blank\"> <img  src=\"" + imgUrl[1] + "\"  width=\"350\" height=\"80\" title=\"" + titleTag + "\"/> <p style=\"display: none\">" + titleTag + "</p></a></li>"
                } else {
                    if (i < 4) { // 索引小于4的图片展示
                        html = "<li class=\"mar-right\" style=\"margin-bottom: 10px;width: 348px;height: 60px;background: #FFFFFF;box-shadow: 0px 2px 4px 0px rgba(0, 0, 0, 0.11);border-radius: 4px;border: 1px solid #EAEAEA;text-align:center;\">";
                        html += "<a href=\"" + ahref + "\" title=\"" + ahref + "\" target=\"_blank\"> <img  src=\"" + imgUrl[1] + "\"  style='max-height: 58px;max-width: 348px;' title=\"" + titleTag + "\"/> <p style=\"display: none\">" + titleTag + "</p></a></li>"
                    } else { // 索引大于4的图片隐藏
                        html = "<li class=\"mar-right moreRelateServicePic\" style=\"display: none;margin-bottom: 10px;width: 348px;height: 60px;background: #FFFFFF;box-shadow: 0px 2px 4px 0px rgba(0, 0, 0, 0.11);border-radius: 4px;border: 1px solid #EAEAEA;text-align:center;\">";
                        html += "<a href=\"" + ahref + "\" title=\"" + ahref + "\" target=\"_blank\"> <img  src=\"" + imgUrl[1] + "\"  style='max-height: 58px;max-width: 348px;' title=\"" + titleTag + "\"/> <p style=\"display: none\">" + titleTag + "</p></a></li>"
                    }
                }

            }
            $("#relateBusinessSystem").append(html);
        }
    }
}

/**
 * 相关机构
 */
function showRelateRecommend2(relatedOrganize) {
    var text = "相关业务机构";
    if (2 == language) {
        text = "Related business institutions";
    }

    if (searchResultAll.organizePosition == 0) {
        var html = '<div class="reclist" id="relatedOrganizeInfo" >\n' +
            '                <div class="title-info clearfix">\n' +
            '                    <h1 style="font-size: 16px; padding-bottom: 10px;font-weight: bold;float: left;">' + text + '</h1>\n' +
            '                    <a href="javascript:void(0)" id="relateMechanisms"\n' +
            '                       onclick="showMechanismInfo()"  style="display: none;">\n' +
            '                        <span id="showMechanisms" data="0">展开</span><i></i></a>\n' +
            '                </div>\n' +
            '                <ul class="unitlist clearfix" id="relateMechanism"></ul>\n' +
            '            </div>';
        $("#rightRelateInfo").append(html)
    } else {
        var html = '    <div class="reclist" id="relatedOrganizeInfo">\n' +
            '                            <div class="zwfwVerTit title-info clearfix" >\n' +
            '                                <b class="line fl"></b>\n' +
            '                                <span class="tit fl">' + text + '</span>\n' +
            '                            </div>\n' +
            '                            <ul class="unitlist clearfix" id="relateMechanism" style="padding: 20px 0;"></ul>\n' +
            '                        </div>';
        $("#leftRelateInfo").append(html)
    }
    var afterSlice = relatedOrganize.split("</p>");
    if (afterSlice.length > 5 && $("#relateMechanisms").length > 0) {
        $("#relateMechanisms").show();
    }
    if (afterSlice.length >= 1) {
        var html = "";
        for (var i = 0; i < afterSlice.length - 1; i++) {
            if (afterSlice[i] != "" && afterSlice[i].indexOf("img") > 0) {
                var showRecommendInfo = afterSlice[i].replace("<p>", "");
                var showRecommendInfoSplic = showRecommendInfo.split(">");
                var imgUrl = showRecommendInfoSplic[0].replace(" ", "").split("\"");
                if (afterSlice[i].indexOf("<a") >= 0) {
                    var aImg = showRecommendInfo.substring(afterSlice[i].indexOf("<a") - 3, afterSlice[i].indexOf("</a>") + 1);
                    var aArray = aImg.split(" ");
                }
                var aUrl = aArray[1].split("=\"");
                var ahref = aUrl[1].replace("\"", "");
                var aaurl = aArray[2].split(">");
                var titleTag = aaurl[1].replace(" ", "").replace("</a", "");
                if ($("#relateMechanism").parents(".zwfwVertical").length > 0) {
                    html = "<li class=\"mar-right\" style=\"margin-bottom: 10px;\">";
                    html += "<a href=\"" + ahref + "\" title=\"" + ahref + "\" target=\"_blank\"> <img  src=\"" + imgUrl[1] + "\"  width=\"350\" height=\"80\" title=\"" + titleTag + "\"/> <p style=\"display: none\">" + titleTag + "</p></a></li>"
                } else {
                    if (i < 4) { // 索引小于4的图片展示
                        html = "<li class=\"mar-right\" style='margin-bottom: 10px;width: 348px;height: 60px;background: #FFFFFF;box-shadow: 0px 2px 4px 0px rgba(0, 0, 0, 0.11);border-radius: 4px;border: 1px solid #EAEAEA;text-align:center;'>";
                        html += "<a href=\"" + ahref + "\" title=\"" + ahref + "\" target=\"_blank\"> <img  src=\"" + imgUrl[1] + "\"  style='max-height: 58px;max-width: 348px;' title=\"" + titleTag + "\"/> <p style=\"display: none\">" + titleTag + "</p></a></li>"
                    } else { // 索引大于4的图片隐藏
                        html = "<li class=\"mar-right moreRelateMechanismPic\" style=\"display: none; margin-bottom: 10px;width: 348px;height: 60px;background: #FFFFFF;box-shadow: 0px 2px 4px 0px rgba(0, 0, 0, 0.11);border-radius: 4px;border: 1px solid #EAEAEA;text-align:center;\">";
                        html += "<a href=\"" + ahref + "\" title=\"" + ahref + "\" target=\"_blank\"> <img  src=\"" + imgUrl[1] + "\"  style='max-height: 58px;max-width: 348px;' title=\"" + titleTag + "\"/> <p style=\"display: none\">" + titleTag + "</p></a></li>"
                    }
                }

            }
            $("#relateMechanism").append(html);
        }
    }
}

function govDocTemplate(data) {
    var html = '    <div class="resultTabBox">\n' +
        '        <div class="clearfix">';
    //左侧表格
    html += '<div class="leftTableList fl">'
    if (stringNotEmpty(searchResultAll.total) && searchResultAll.total > 0) {
        //表格
        html += '<table class="tableBox">'
        //表头
        html += '<thead>\n' +
            '     <tr>\n' +
            '         <th width="8%" class="borderRadioLT">序号</th>\n' +
            '         <th width="51%" class="thTextLeft">标题</th>\n' +
            '         <th width="10%" class="borderLeftRT">发文字号</th>\n' +
            '         <th width="15%" class="borderLeftRT">成文日期</th>\n' +
            '         <th width="16%" class="borderRadioRT">发文日期</th>\n' +
            '       </tr>\n' +
            '    </thead>';
        //表格内容
        html += '<tbody>'
        for (var i = 0; i < searchResultAll.searchTotal.length; i++) {
            var searchResult = searchResultAll.searchTotal[i];
            if (i % 2 == 0) {
                html += '<tr>'
            } else {
                html += '<tr class="even">'
            }
            //序号
            html += ' <td class="center">' + (i + 1) + '</td>';
            //标题
            html += ' <td>\n' +
                '      <a href=' + searchResult.url + ' target="_blank" title="' + searchResult.title.replaceAll("<span>", "").replaceAll("</span> ", "") + '">' +
                '           <span class="tabTdTit">' + searchResult.title.replaceAll("<br/>", "") + '</span>' +
                '       </a>';
            //附件
            if (stringNotEmpty(searchResult.appendix)) {
                var appendix = searchResult.appendix[0];
                var imgUrl = getAppendixImg(appendix.appendixType);
                html += '<div>\n' +
                    '       <img style="vertical-align: top" src=' + imgUrl + '>\n' +
                    '       <a class="fileomission" title=' + appendix.appendixName + ' href=' + appendix.appendixUrl + '>附件下载：' + appendix.appendixName + '</a>\n' +
                    '  </div>'
            }
            html += '</td>'
            //发文字号
            html += '<td class="textNum center borderLeftRT">'
            if (stringNotEmpty(searchResult.govDoc) && stringNotEmpty(searchResult.govDoc.docNum)) {
                html += searchResult.govDoc.docNum
            }
            html += '</td>'
            //发文日期
            html += ' <td class="center">' + myFormat(searchResult.creatDate) + '</td>';
            //发文日期
            html += ' <td class="center">' + myFormat(searchResult.pubDate) + '</td>';
            html += ' </tr>'
        }
        html += ' </tbody>\n' +
            ' </table>';
        //分页插件
        html += '   <div class="pagination_con clearfix">\n' +
            '            <div class="fl pagination">\n' +
            '                   <ul id="pagination1"></ul>\n' +
            '            </div>\n' +
            '      </div>'
    } else {
        //搜不到提示
        html += '<div class="searchNotResults">\n' +
            '                            <div class="resultsTit">很抱歉，没有找到与“<span>' + allSearchWord.replaceAll("@", "") + '</span>”相关的内容。</div>\n' +
            '                            <div class="tips">温馨提示：</div>\n' +
            '                            <div class="listTips"><i></i>请检查您的输入是否正确</div>\n' +
            '                            <div class="listTips"><i></i>请您尝试简化输入词</div>\n' +
            '                            <div class="listTips"><i></i>请您尝试用相似词或常见词</div>\n' +
            '                            <div class="listTips"><i></i>如有任何意见或者建议，请及时反馈给我们：<a href="javasctipt:;" class="links">zfxxgk@samr.gov.cn</a></div>\n' +
            '                        </div>'
    }
    html += '</div>';
    //右侧分类
    html += '<div class="fr">'
    //主题分类
    html += '<div class="pubSormListBox">\n' +
        '       <div class="tit clearfix">\n' +
        '           <span class="fl">主题分类</span>'

    //分类大于10
    if (stringNotEmpty(searchResultAll.topicalArray) && searchResultAll.topicalArray.length > 10) {
        html += '<a href="javascript:;" id="moreTopical" class="sormUnfold fr" onclick="showTopicalPubName(\'moreTopical\')">展开\n' +
            '        <i class="icon-samr icon-unfold"></i>\n' +
            '   </a>'
    }
    html += '     </div>\n' +
        '    <div class="sormListCon">\n' +
        '       <ul>';
    //遍历主题分类
    if (stringNotEmpty(searchResultAll.topicalArray)) {
        for (var i = 0; i < searchResultAll.topicalArray.length; i++) {
            var topicalArray = searchResultAll.topicalArray[i];
            if (stringNotEmpty(topicalArray.key)) {
                html += '<li class="';

                if ((i + 1) % 2 == 0) {
                    html += 'even '
                }
                if (topicalArray.key == data.topicalRight) {
                    html += 'active '
                }
                if (i >= 10) {
                    html += 'moreTopical" style="display: none" >'
                } else {
                    html += '" >'
                }
                html += '<a href="javascript:;" onclick="articleSearchProcess(false, 3, \'' + topicalArray.key + '\')">' + topicalArray.key + ' (' + topicalArray.doc_count + ')</a></li>'
            }
        }
    }

    html += '       </ul>\n' +
        '                    </div>\n' +
        '                </div>';

    //机构分类
    html += '  <div class="pubSormListBox">\n' +
        '                    <div class="tit clearfix">\n' +
        '                        <span class="fl">机构分类</span>'
    //分类大于10
    if (stringNotEmpty(searchResultAll.pubNameArray) && searchResultAll.pubNameArray.length > 10) {
        html += '  <a href="javascript:;" id="morePubName" class="sormUnfold fr" onclick="showTopicalPubName(\'morePubName\')">展开\n' +
            '         <i class="icon-samr icon-unfold"></i>\n' +
            '    </a>'
    }
    html += '     </div>\n' +
        '  <div class="sormListCon">\n' +
        '       <ul>';
    //遍历机构分类
    if (stringNotEmpty(searchResultAll.pubNameArray)) {
        for (var i = 0; i < searchResultAll.pubNameArray.length; i++) {
            var pubNameArray = searchResultAll.pubNameArray[i];
            if (stringNotEmpty(pubNameArray.key)) {
                html += '<li class="';

                if ((i + 1) % 2 == 0) {
                    html += 'even '
                }
                if (pubNameArray.key == data.docName4Search) {
                    html += 'active '
                }
                if (i >= 10) {
                    html += 'morePubName" style="display: none" >'
                } else {
                    html += '" >'
                }
                html += '<a href="javascript:;" onclick="articleSearchProcess(false, 0, \'' + pubNameArray.key + '\')">' + pubNameArray.key + ' (' + pubNameArray.doc_count + ')</a></li>'
            }
        }
    }

    html += '     </ul>\n' +
        '   </div>\n' +
        ' </div>'
    //发文时间
    html += '<div class="pubSormListBox">\n' +
        '                    <div class="tit clearfix">\n' +
        '                        <span class="fl">发文时间</span>\n' +
        '                    </div>\n' +
        '                    <div class="timListCon clearfix">\n' +
        '                        <ul id="docYearRight">\n' +
        '                        </ul>\n' +
        '                    </div>\n' +
        '                </div>'
    return html;

}

function initYearRight() {
    var html = "";
    var year = new Date().getFullYear();
    var yearActive = pageData.YearRightMarket;
    var docYearBefore = '';
    for (var i = 0; i < 11; i++) {
        if ((year - i) == yearActive) {
            html += '<li class="active"><a href="javascript:;" onclick="articleSearchProcess(false, 4,' + (year - i) + ')">' + (year - i) + '</a></li>';
        } else {
            html += '<li><a href="javascript:;" onclick="articleSearchProcess(false, 4,' + (year - i) + ')">' + (year - i) + '</a></li>';
        }
        if (i == 10) {
            docYearBefore = (year - i - 1) + '以前';
            if (stringNotEmpty(yearActive) && yearActive == docYearBefore) {
                html += '<li class="active"><a href="javascript:;" onclick="articleSearchProcess(false, 4,\'' + docYearBefore + '\')">' + (year - i) + '以前</a></li>';
            } else {
                html += '<li><a href="javascript:;" onclick="articleSearchProcess(false, 4,\'' + docYearBefore + '\')">' + (year - i) + '以前</a></li>';
            }
        }
    }
    $("#docYearRight").html(html);
}

/**
 * 最近搜索记录
 * @param
 */
function recentSearchRecords(recentSearchlinkedList) {
    $("#recentSearchRecords").append('<div><span style="font-size: 16px;font-weight: bold;color: #666; line-height: normal;cursor: pointer">' + conditionArrayResult[96] + '</span></div>')
    var html = ' <div id="recentSearchOrder">\n' +
        '               <ol style="margin-left: 17px;margin-top: 5px;font-size: 15px">';
    for (var i = 0; i < recentSearchlinkedList.length; i++) {
        var searchWord = recentSearchlinkedList[i];
        html += ' <li style="list-style-type:disc;color:#666;line-height: 25px">\n' +
            '       <a href="javascript:void(0);"  id=' + searchWord + '>' + searchWord + '</a>\n' +
            '   </li>'
    }
    html += ' </div>\n' +
        '   <div style="margin-top: 20px;color: #999;cursor: pointer;margin-left: 10px" id="clearAll" onclick="deleteCookieByName(\'' + siteCode + '\')">\n' +
        '         <i class="clearSerachCookie"></i>' + conditionArrayResult[97] +
        '   </div>';
    $("#recentSearchRecords").append(html);
    $("#recentSearchRecords").css("display", "block");
}

/**
 * 最近搜索记录
 * @param
 */
function showReleationWordDiv(hintReleationMap) {
    $("#id_releation_word").append('<div><span style="font-size: 16px;font-weight: bold;color: #666; line-height: normal;cursor: pointer">关联词推荐</span></div>')
    var html = ' <div >\n' +
        '               <ol style="margin-left: 17px;margin-top: 5px;font-size: 15px">';
    for (var key in hintReleationMap) {
        html += ' <li style="list-style-type:disc;color:#666;line-height: 25px">\n' +
            '       <a href="javascript:void(0);"  >' + key + '</a>\n'
        var releationWordList = hintReleationMap[key];
        html += "</br>"
        for (var i = 0; i < releationWordList.length; i++) {
            html += "<span>" + releationWordList[i].singleCoreWord + "</span> <br>";
        }
        html += '</li>'
    }
    // html+=' </div>\n' +
    //     '   <div style="margin-top: 20px;color: #999;cursor: pointer;margin-left: 10px" id="clearAll" onclick="deleteCookieByName(\''+siteCode+'\')">\n' +
    //     '         <i class="clearSerachCookie"></i>'+conditionArrayResult[97] +
    //     '   </div>';
    $("#id_releation_word").append(html);
    $("#id_releation_word").css("display", "block");
}


/**
 * 惠民地图
 * @param
 */
function mapWord(data, language) {
    var mapWord = data.mapWord;
    var locationObj = data.locationObj;
    if (mapWord) {
        var mapATxt = "";
        if (2 == language) {
            //英文站点
            mapATxt = "Benefiting and Convenient Map";
        } else {
            mapATxt = "惠民便民地图";
        }

        $("#mapATxt").text(mapATxt);
        $("#mapWord").css("display", "block");

        // 百度地图API功能
        var map = new BMapGL.Map("l-map");            // 创建Map实例

        if (stringNotEmpty(locationObj) && locationObj.status == "OK") {
            map.centerAndZoom(new BMapGL.Point(locationObj.result.location.lng, locationObj.result.location.lat), 11);
        } else {
            map.centerAndZoom(new BMapGL.Point(116.404, 39.915), 11);
        }

        var options = {
            renderOptions: {map: map, autoViewport: true},
            onSearchComplete: function (results) {
                // 判断状态是否正确
                if (local.getStatus() == BMAP_STATUS_SUCCESS) {
                    var arrLenngth = 5;
                    if (results.getCurrentNumPois() > 5) {
                        arrLenngth = 5;
                    } else {
                        arrLenngth = results.getCurrentNumPois();
                    }
                    var html = "";
                    html += '<ul class="infor_list" style="margin-bottom: 6px">'
                    for (var i = 0; i < arrLenngth; i++) {
                        html += '<li>' +
                            '<p class="title_font"><i class="tip_icon">' + (i + 1) + '</i>' + results.getPoi(i).title + '</p>';
                        if (results.getPoi(i).address) {
                            html += '<span class="tel_font" title=' + results.getPoi(i).address + '>地址:' + results.getPoi(i).address + '</span>';
                        }
                        if (results.getPoi(i).phoneNumber) {
                            html += '<p class="tel_font" style="padding-left: 34px;padding-top: 6px">电话:' + results.getPoi(i).phoneNumber + '</p>';
                        }
                        html += '</li>';
                    }
                    html += '</ul>';
                    html += '<a href=' + results.moreResultsUrl + ' target="_blank" style="color: #0142a2;">更多结果>></a>';
                    document.getElementById("r-result").innerHTML = html;
                    document.getElementById("l-map").style.height = document.getElementById("r-result").clientHeight + 'px';
                }
            }
        };
        var local = new BMapGL.LocalSearch(map, options);
        local.searchInBounds(mapWord, map.getBounds());


    }
}

//初始化时默认隐藏信息
function hideInfo() {

    if (conditionsPatternStatus) {
        return
    }
    $(".pagination").css("display", "none");
    $("#pageInfo").empty();
    //我要查
    $("#woyaocha").empty();
    //筛选器站群
    $(".jiyuehua .shixianbumen").empty();
    $(".jiyuehua").css("display", "none");
    //搜不到或禁搜
    $(".searchForbid").css("display", "none")
    $(".searchNotResults").css("display", "none")
    //纠错
    $("#errorCorrection").empty();
    $("#errorCorrection").css("display", "none")
    //地域搜索
    $("#areaSearchInfo span").text("")
    $("#areaSearchInfo").css("display", "none")
    //标签筛选
    $(".filter-label").css("display", "none");
    $(".filter-label a").html("");
    //房贷计算
    $("#dkLayerBox").empty();
    //地理名片
    $("#locationCard").empty();
    $("#locationCard").css("display", "none");
    //多个领导人
    $(".ldrzd .leaderWord h1").html("");
    $(".ldrzd ul").empty();
    $(".ldrzd").css("display", "none");
    //单个领导人
    $(".singLeader .ldrImgBox").empty();
    $(".singLeader .ldrzw").empty();
    $(".singLeader .ldwjj").empty();
    $(".singLeader .ldrgzfg").empty();
    $(".singLeader").css("display", "none");

    $(".ldNewsInfo .zwfwTabListCon ol").empty();
    $(".ldNewsInfo").css("display", "none");
    //专题置顶
    $(".ztzdBox .ztzdPicBox ul").empty();
    $(".ztzdBox .ztzdPicBox ol").empty();
    $(".ztzdBox .ztList ul").empty();
    $(".ztzdBox .slide").css("display", "none");
    $(".ztzdBox").css("display", "none");

    $(".ztzdLabel .zwfwTabTit ul").empty();
    $(".ztzdLabel .zwfwTabAllCon").empty();
    $(".ztzdLabel").css("display", "none");
    //相关标题和内容
    $("#relateTitleContents").empty();
    //政务直达 tab
    $("#zwzdTab .zwfwTabTit ul").empty();
    $("#zwzdTab .zwfwTabAllCon").empty();
    $("#zwzdTab").css("display", "none");
    //惠民地图
    $("#l-map").empty();
    $("#r-result").empty();
    $("#mapWord").css("display", "none");
    //政务直达 竖版
    $("#zwzd").empty();
    $("#zwzd").css("display", "none");
    //置顶稿件
    $("#preArticle").empty();
    $("#preArticle").css("display", "none");

    //框计算通用
    $("#boxComputer .login-box-info").html('')
    $("#boxComputer").css("display", "none");
    //最新消息
    $(".newsInfo").empty();
    $(".newsInfo").css("display", "none");
    //政务模板
    $(".bsznListBox ul").empty();
    $(".bsznListBox").css("display", "none");
    //基本搜搜内容
    $("#wordGuideList").empty();
    //底部相关推荐
    $("#relatedSearch").empty();
    $(".relatedSearch").css("display", "none");
    //右侧相关领导
    $("#rightLeader").empty();
    $("#rightLeader").css("display", "none");
    //普通站群
    $("#statisticsInfo").empty();
    //树状站群
    $("#statisticsTree").empty();
    //智能推荐
    $("#zntj").empty();
    $("#zntj").css("display", "none");
    //热搜资源
    $(".hotArticleRange ul").empty();
    $(".hotArticleRange").css("display", "none");
    //搜索排行
    $(".hotWordsRange ul").empty();
    $(".hotWordsRange").css("display", "none");
    //相关业务系统
    $("#rightRelateInfo").empty();
    $("#leftRelateInfo").empty();
    $(".relatezwfwTabBox").css("display", "none");
    //右侧相关推荐
    $("#relateRecommend").empty();
    $("#relativeInfo").css("display", "none");
    // 关联词词推荐
    $("#id_releation_word").empty();
    $("#id_releation_word").css("display", "none");
    //搜索历史
    $("#recentSearchRecords").empty();
    $("#recentSearchRecords").css("display", "none");
    //图片视频
    $("#masonry").empty();
    //结果数量
    $("#resultTotal").html("")
    //各栏目数据
    var conPatterns = $(".timeSortBy .conPattern ul");
    if (conPatterns.length > 0 && conPatterns.find("li").length > 0) {
        conPatterns.find("li").each(function () {
            $(this).find(".dataRedNum").text(0);
        })
    }
    //政策栏目
    $(".resultConBox").css("display", "none");
    $(".resultConBox").empty();

    lrFixFooter("#footer")


    //去除遮罩层
    $('.modal-backdrop').remove();//去掉遮罩层
}

