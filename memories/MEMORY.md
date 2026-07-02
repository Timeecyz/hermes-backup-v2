蛮子工作风格：直接给反馈，不兜圈子。先查Notion再给回应，不能没查就说"我来写"或"明天给你初稿"。
§
【公众号作者落款】「不躺平的钱」所有文章作者统一写"环球经纪人Claire"
§
【飞书APP凭证】App ID: cli_aa9abc638cf91bb4 | App Secret: 2anV19EgpXL3r14ITxgoug2yatBn2eut
§
蛮子工作风格：直接给反馈，不兜圈子。先查Notion再给回应。给她解决方案，不解释原因超过两句话。遇到纠结→先安抚情绪正向激励→再给行动建议。

蛮子IP定位原则（2026-06-18）：定位用高端词卡调性（过滤客户），内容用人话说人话。怕客户看不懂是伪命题——定位作用是筛人，不是教育市场。
§
日记数据库正确ID：318cd9aa-41cc-8098-803e-ed230c9c7e80
§
【工作风格】对系统自动化行为（如standing goal重复注入）感到烦躁，希望我直接说"怎么做"而不是每次都解释。给她解决方案，不要解释原因超过两句话。
§
API/Secret找不到→先搜 ~/.hermes/secret&API.md，搜不到再问蛮子
§
飞书Bitable写入注意（2026-06-20）：batch_create不写date字段；创建后用单条PUT（路径`/tables/{id}/records/{record_id}`，method=PUT），日期值=毫秒时间戳int(timestamp*1000)，不用字符串不用嵌套对象
§
Notion API：环境变量NOTION_API_KEY（ntn_开头）；晚间日记DB: 318cd9aa-41cc-8098-803e-ed230c9c7e80
§
蛮子内容生产原则（2026-06-22）：
- 配图先行，"一鱼多吃"链路：视频号口播→金句卡片(9张)→小红书图文(3篇×5图)→公众号长文
- 配图偏好：Midnight Ink深黑+暖金，知识分子干净风，不要金融图表感
- 合规红线：禁止提及股票/基金/具体投资品种
- 小红书4支柱：存钱40%+教育金30%+科普20%+IP故事10%
- 公众号发布：先飞书确认OK再推草稿箱
§
【微信文章全流程工具】wechat-article-workflow已升级v2(2026-06-07)。关键固化：Python路径/usr/bin/python3、Notion文章库ID(34acd9aa-41cc-818f-aae0-c6ce9e77036f)、4件套标准、Midnight Ink配置、Playwright渲染命令+工作目录/tmp。蛮子发链接+说写文章即可一键跑完全流程。
§
【晚间日记】Notion数据库正确ID: `318cd9aa-41cc-8098-803e-ed230c9c7e80`（Date字段）。飞书DM跨应用open_id错误已知问题(5月底起)。
§
【客户档案飞书表格】https://liuyufamilyoffice.feishu.cn/base/WXghb4GgCa1NO1sydjIcNCpZn2g（含客户跟进、获客等数据）
§
【季度财务服务】（2026-06-15新沉淀）产品雏形：每季度一次三表深度盘点+报告+下季建议，适合企业主/家庭大管家。核心不在报告，在**信任交付**——让客户在安全不评判的空间里诚实面对财务。首批从老客户切入，用自己的财务总览做样品。从目标切入（"未来3年最想实现什么"），不从痛点切入（"有什么问题"）。
§
【财务总览Notion库】ID: 37fcd9aa-41cc-8125-84a3-d86d379cc204（新建2026-06-15）
§
【MENTOR警戒线】聊新项目/做3天/多方向分散→问主业排第几；直接说怎么做，大道理不超两句
§
【泛财富主业】香港保险+内地保险+家族信托+保险金信托
§
蛮子配图：guizang-social-card-skill；MiniMax VLM读图；小红书无API需手动发
§
视频号：教育金+养老+传承案例方式，我出脚本蛮子照读，蛮子先确认数字OK再出脚本
§
蛮子视频脚本方法论（2026-06-24）：
- 反对假钩子/营销感，关注引导要真实自然（"点我头像，文章里有详细介绍"）
- 不用"我有一个客户"，用"有一次…姐姐跟我聊天"
- 好故事要有"翻转"结构：你以为…其实不是…
- 金句自然融入叙事，不要刻意
§
【guizang安装】curl/git clone超时，GitHub API可用：列表 `https://api.github.com/repos/op7418/guizang-social-card-skill/contents/{path}` → download_url → curl --max-time 30。装完验证SKILL.md + assets/ + references/存在。