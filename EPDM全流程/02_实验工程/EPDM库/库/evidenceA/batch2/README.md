# 材料证据数据库 A2 · 2026-12-13

[打开需求与证据检索](../../taskB/需求与证据检索.html)　·　[SQLite](materials.sqlite)　·　[第二批观测](第二批观测.csv)　·　[分组覆盖](覆盖矩阵.csv)　·　[可描述观测](可描述观测.csv)

## 采集与入库

按题名、会议编号 D1-11113_2022 和作者检索，仅找到[收费入口](https://www.e-cigre.org/publications/detail/d1-11113-2022-experimental-investigations-on-electro-thermal-ageing-of-epdm-for-hvdc-cable-joints.html)、会议议程和相关研究，未定位可公开下载的同题全文或幻灯片，已跳过。无需用户购买或登录。

64个首轮目标包括供应商、目录镜像、论文、专利和8个元数据请求。Crossref与OpenAlex按DOI合并出458条[题录](题录.csv)，其中122条标题初筛命中，继续请求51个开放链接。总计115个URL，77个返回内容，按响应体分为42个不同哈希的PDF、8个JSON及27个网页或其他内容。不同文件不一定代表不同研究，部分是既有来源的原件复查。另有38个未取得完整响应，含21个访问规则限制或不可达、13个HTTP错误和4个传输失败。详见[采集清单](采集清单.csv)。13个[专利页面](专利初筛.csv)只做线索识别，未将检出的字符串当作试验结果。未对所有全文完成逐页审阅。

数据库保留原台账2745条、上批104条及5条背景、第二批725条，共3579条。包含文本、旧转录、重复测量、复核记录和模型参数。原编号连接28条历史转录，旧记录仍暂缓。全库允许组内描述的记录由241增至426，涉及49个暂定牌号键。身份未定的论文键仍有别名风险。试样数、牌号键数和独立研究数不能混用。

|第二批来源|记录数|用途|
|---|---:|---|
|[ENEOS](https://www.eneos-materials.com/english/products/s_rubber/pdf/epm_epdm_en.pdf)、[505A](https://sumitomo-chem.com.sg/files/505A-20220701.pdf)、[5206](https://sumitomo-chem.com.sg/files/5206-20220701.pdf)|100|18个ENEOS牌号，另有2个住友牌号。14个明确0 phr，2个仅声明Non-Oil，未换算成数值零|
|[直流中间接头研究](https://doi.org/10.1049/hve2.12502)|4|表1及图10a正文，NORDEL 4725P一种基体，30℃下ZnOk质量分数0、10%、20%、30%的试片导热率分别为0.142、0.165、0.173、0.205 W/(m·K)。未证明附件合格|
|[终端电导](https://www.mdpi.com/2073-4360/14/21/4625)|12|8个双对数斜率进入描述。4个场强因表4标MV/mm而测试段标kV/mm暂缓，标准值留空|
|[直流附件压力试验](https://www.mdpi.com/2073-4360/17/18/2523)|12|8个DSC值，3个体击穿值和1个界面电压增量。图13的2.25 kV仅是两方案差值，不能转换成绝对击穿场强|
|[吉林4045](https://www.mdpi.com/2073-4360/14/6/1205)|32|5个配方的力学对照，以及两端配方老化前后热重分析。原值保留±项。未与其他厂商4045合并|
|[3760P](https://www.mdpi.com/2073-4360/15/10/2329) 和 [Keltan 2470](https://www.mdpi.com/2073-4360/12/3/582)|29|硫化指标、热氧老化水接触角和热失重温度。接触角不能代表服役寿命|
|[Keltan 2021-9 镜像](https://chembase-st.com/wp-content/uploads/Keltan-grades-list-2021-9.pdf) 和 [ZnO 章节](https://doi.org/10.5772/intechopen.1014156)|194|170个列位置解析值待复核，24条按组成对应牌号的关联待核|
|[4640 预印本 v1](https://doi.org/10.21203/rs.3.rs-10931593/v1)|342|267个试样值与75个Weibull拟合量分列。原表三个横杠见[缺失记录](试片缺失值.csv)。未参与工程判断|

## 数据使用

- observations 保存原始行。active 仅开放组内描述。coverage 按来源、场景、层级、指标和工况去重。不同温度、不同版本和原胶／试片不得混算。未建立同条件五维完整标签，也未更新旧预测模型。
- observed_grades 可查身份前缀。grades 和 sources 是原始映射和历史来源。documents 与 metrics 为全量观测投影。downloads、references_oa、patents 分别存下载记录、题录、专利线索。新增证据可按网址或来源中的PDF键与采集清单交叉定位。Z25为在线原文和本地论文核对。
- [差异复核](差异复核.csv)只列原胶数值差异线索。条件不一致时须先核方法和统计口径。conflicts 保留旧冲突。review_queue 详列第二批[540条待核与对照](待核与对照.csv)。未做第二人独立复核。
- 本包与原管理库分离。缓存仅供本机复查，避免外发。更新网页不自动改变本快照。采集目录名按URL摘要生成，原文件SHA256与目录键不同。

## 任务 B 已启动

双击上方 HTML，先输入“中间接头 4725P 30℃ 导热率”，点击生成需求卡、核对并确认。页面下方可点击五维矩阵。支持单指标、包含边界的区间、部分中文同义词和拉伸单位换算、非充油证据、冲突展示、查询JSON下载。输入“3722P 门尼 ML(1+4)125℃≤19”单列18和20，均不据此判为合格。热老化时间和温度见处理历史。无测试程序时不做门尼比较。

原型以SQLite生成页面快照，浏览器离线查表，Python用绑定参数独立复算。原型未接入在线大模型、语义检索或原管理页。未配置在线密钥。复杂否定、多指标联立、严格边界和偏好排序不在本次验收内，未识别条件需以卡片为准。没有采购、付费或发送任何密钥。

## 复现

从本目录用PowerShell执行。需本机原文缓存、pdftotext、Python及测试环境里的Edge和Playwright。原文下载与题录发现由collect.py、discover.py --fetch负责。重建本版时无需联网，保留缓存与题录。在线重采可能改变快照，建议另建版本目录。

~~~powershell
$py="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
& $py build.py
Set-Location ../../taskB
& $py make.py
$env:NODE_PATH="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules"
node test.cjs
& $py replay.py (Get-ChildItem cases/*.json).FullName
~~~

已通过SQLite完整性、编号唯一、缺失隔离、零充油计数、来源定位和接头独立牌号数检查。16个离线输入测试覆盖缺条件、边界矛盾、单位、无解和冲突。12份可导出查询在SQLite上按编号和顺序复算一致。其余4个输入被要求补齐或拆分。测试是固定回归用例，不代表真实用户准确率。
