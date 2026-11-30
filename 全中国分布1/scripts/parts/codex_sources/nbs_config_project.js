//此处可覆盖系统默认配置文件
const host = location.host;
window.$$config = {
    webRoot: {
	    chart: "/dg/chart/",
	    default:"/dg/website/"
    },
    mapNumber: "GS（2023）161号",
    metadata: {
	 indicNickNameSwitch: true,
	 reviseMinYear: 1990,
	 backSealingSwitch: false,
     indicatorCodeEditing: false
    },
    setting_public_whitelist: [
        //允许加载的url地址
        {
            "setting_public_white_list.domain": "*://*:*",
        },
    ],
    reportFormDesigner: {
        //是否允许制度再设计
        designAgain: false
    },
    // setting_socket_path: "ws://192.168.0.244:9095/dg/ws/api/jupyter",
    http: { timeout: 0 },
	home_menu: [{
		"_id": "kgwYEKM5",
		"name": "目标监测",
		"icon": "",
		"imgUrl": "common/img/目标监测.png",
		"backgroundColor": "",
		"foreColor": "",
		"type": "default",
		"url": "#/mobile/publicrelease/app/monitor/mobile-monitor",
		"openType": "0",
		"showPicture": "",
		"showTemplate": "",
		"showContent": "",
		"scrollDom": "body",
		"dialogWidth": "",
		"dialogHeight": ""
	},
	{
		"_id": "fjefTlIM",
		"name": "最新发布",
		"icon": "",
		"imgUrl": "common/img/最新发布.png",
		"backgroundColor": "",
		"foreColor": "",
		"type": "default",
		"url": "#/mobile/publicrelease/app/newpublish/mobile-newpublishlist",
		"openType": "0",
		"showPicture": "",
		"showTemplate": "",
		"showContent": "",
		"scrollDom": "body",
		"dialogWidth": "",
		"dialogHeight": ""
	},
	{
		"_id": "rAwGByDQ",
		"name": "全国数据",
		"icon": "",
		"imgUrl": "common/img/全国数据.png",
		"backgroundColor": "",
		"foreColor": "",
		"type": "default",
		"url": "#/mobile/publicrelease/app/nationwide/mobile-nationwide",
		"openType": "0",
		"showPicture": "",
		"showTemplate": "",
		"showContent": "",
		"scrollDom": "body",
		"dialogWidth": "",
		"dialogHeight": ""
	},
	{
		"_id": "RwG3APsv",
		"name": "地区数据",
		"icon": "",
		"imgUrl": "common/img/地区数据.png",
		"backgroundColor": "",
		"foreColor": "",
		"type": "default",
		"url": "#/mobile/publicrelease/app/area/mobile-locationarea",
		"openType": "0",
		"showPicture": "",
		"showTemplate": "",
		"showContent": "",
		"scrollDom": "body",
		"dialogWidth": "",
		"dialogHeight": ""
	},
	{
		"_id": "2zx9zRBu",
		"name": "城市数据",
		"icon": "",
		"imgUrl": "common/img/城市数据.png",
		"backgroundColor": "",
		"foreColor": "",
		"type": "default",
		"url": "#/mobile/publicrelease/app/city/mobile-city",
		"openType": "0",
		"showPicture": "",
		"showTemplate": "",
		"showContent": "",
		"scrollDom": "body",
		"dialogWidth": "",
		"dialogHeight": ""
	},
	{
		"_id": "Y8wnqWfM",
		"name": "国际数据",
		"icon": "",
		"imgUrl": "common/img/国际数据.png",
		"backgroundColor": "",
		"foreColor": "",
		"type": "default",
		"url": "#/mobile/publicrelease/app/international/mobile-international",
		"openType": "0",
		"showPicture": "",
		"showTemplate": "",
		"showContent": "",
		"scrollDom": "body",
		"dialogWidth": "",
		"dialogHeight": ""
	},
	{
		"_id": "xpq1UsTb",
		"name": "经普专题",
		"icon": "",
		"imgUrl": "common/img/经普专题.png",
		"backgroundColor": "",
		"foreColor": "",
		"type": "default",
		"url": "#/mobile/publicrelease/app/jingpuzhuanti/mobile-jingpuzhuanti",
		"openType": "0",
		"showPicture": "",
		"showTemplate": "",
		"showContent": "",
		"scrollDom": "body",
		"dialogWidth": "",
		"dialogHeight": ""
	},
	{
		"_id": "JVceyXb5",
		"name": "数据解读",
		"icon": "",
		"imgUrl": "common/img/数据解读.png",
		"backgroundColor": "",
		"foreColor": "",
		"type": "default",
		"url": "#/mobile/publicrelease/app/mobile-message",
		"openType": "0",
		"showPicture": "",
		"showTemplate": "",
		"showContent": "",
		"scrollDom": "body",
		"dialogWidth": "",
		"dialogHeight": ""
	},
	{
		"_id": "YUF1lnAe",
		"name": "发布日程",
		"icon": "",
		"imgUrl": "common/img/发布日程.png",
		"backgroundColor": "",
		"foreColor": "",
		"type": "default",
		"url": "#/mobile/publicrelease/app/mobile-schedule",
		"openType": "0",
		"showPicture": "",
		"showTemplate": "",
		"showContent": "",
		"scrollDom": "body",
		"dialogWidth": "",
		"dialogHeight": ""
	}],
    setting_public_upload_split_threshold: 524288000,
    // 关闭前端缓存
    setting_public_layoutviewcache: false,
    //是否开启二包项目汇总表对老数据的兼容功能
    setting_public_eb_summary_enabled_data_compatible: true,
    //setting_public_default_page_title: "数据管理平台",
    setting_public_stats_statistic_ctemp_key:"statistic_ctemp",
    setting_public_stats_statistic_ct_version_key:"statistic_ct_version",
    setting_public_stats_statistic_ctask_key:"statistic_ctask",
    setting_public_stats_statistic_mark_key: "statistic_mark",
    setting_public_stats_statistic_temp_key:"statistic_temp",
    setting_public_dm_olap_analyse_rule: "olap_module",
    setting_public_back_workbench_url: "tjy/sso/toPlatform?appName=dg&redirectPath=%2Fspecially.html%23%2Fpc%2Fplatform%2Fhome%2Fmain",
    setting_public_token_invalid: "您长时间未操作，登录已下线，请重新登录",
    setting_public_tokenkey: "dg_authorization_token",
    setting_public_etl_designer_left_head_nav: "etl,outsource,lakesource,sourcecatalogue",
    setting_public_on_watermark: true,
    //防止截图水印默认状态，兼容已经配置好的老页面
    setting_public_default_watermark: true,
    //        //防止截图水印默认显示文字
   setting_public_watermark_text: "@[session('a')]\n@[dateFormat(now(),'yyyy-mm-dd')]",
   //                //防止截图水印默认显示文字透明通道
   setting_public_watermark_text_alpha: "0.5",	
    map_domainUrl: "//" + host + "/chart", /*MineMap根域名地址*/
    map_dataDomainUrl: "//" + host + "/chart", /*MineMap矢量数据服务根域名地址*/
    map_serverDomainUrl: "//" + host + "/chart", /* MineMap矢量数据服务新规范根域名地址 */
    map_spriteUrl: "//" + host + "/chart/minemapapi/v2.1.0/sprite/sprite", /*MineMap底图雪碧图地址*/
    map_serviceUrl: "//" + host + "/chart/service/", /*MineMap后台服务根地址*/
    map_smapServiceUrl: "//" + host + "/chart/service", /*MineMap影像地图瓦片服务根地址*/
    setting_public_alter_password_page:"./page.html#/pc/dsfa/platformhome/alterPassword",
	reportForm2dFieldRule: {
        //附加报表字段前缀
        attachFieldPrefix: false,
        main: ["row", "column"],
        sub: ["column"]
    },
    reportForm2dLabelRule: {
        ignore: ["本期"]
    },
	reportFormDesigner: {
		designAgain: false,
		autoSaveInterval: 0
	},
    //汇总表区分平台和dg标识
    complex_table_is_dg: true,
    setting_olap_show_true: 1,
    setting_security_app_secret: "非涉密平台，严禁处理、传输国家秘密",
    setting_security_app_secret_icon: "./static/img/project/mi.png",
    setting_security_app_secret_text: "非涉密平台，严禁处理、传输国家秘密",
    //数据产品综合台账弹窗地址
    setting_public_eb_indic_query: "/page.html#/pc/macroQuery?da=000000000000&daName=全国",
    //所有综合表设计里面的 显示修订标记是否默认开启，0不开启，1开启，未配置时，为0不开启
    setting_public_default_open_modify_tag: "0",
    setting_visit_num_time: 20000,
	setting_data_page_count_down_num:1000000,
	setting_public_pc_login_page:'/dg/website/page.html#/pc/national/home',
    //制度外综合表查看支持图片
    macro:{
        spreadPlugins: ['shapes','charts','pdf','excelio']
    }
};
