# EPDM 厂家牌号与材料性能库

主表覆盖 15 个厂家或供应主体的 300 条目录记录。适合查找牌号、筛查原胶参数、追溯资料和准备询样。未把实验选型得分、采购价格或候选优先级混入材料属性。产品在目录出现不能证明有现货。

## 使用方式

- 下载 [离线检索器](检索器.html) 后用浏览器打开。无需服务器或网络。关键词按空格取交集，点击结果可查看原始指标、来源与文献。可分别在主表、地区附表和文献中检索，并导出筛选结果。
- [无宏 Excel 压缩包](EPDM数据库_无宏.zip) 内含九张工作表。解压后打开 xlsx。也可直接导入 [牌号总表 CSV](data/grades.csv) 和 [充油核查 CSV](data/oil_review.csv)。CSV 使用 UTF-8 BOM，导入时建议把牌号、记录键和门尼程序设置为文本。
- [SQLite 数据库](epdm.sqlite) 可单独使用。下列命令在本目录运行，需要 Python 3.9 或更高版本，无第三方依赖。

~~~shell
python tools/search.py "KEP 7141" --detail
python tools/search.py --phr 0 --diene ENB --temp 125 --ml 1+4
python tools/search.py --oil 状态待核
python tools/search.py --min-mu 40 --max-mu 65 --temp 125
~~~

命令行简表从左至右为厂家、牌号、充油状态、原报 phr、原报 wt%、第三单体、门尼 MU、程序和温度 ℃。详情按行返回 JSON。查询原报 phr 不匹配估算结果或空值。

## 充油复核

以商品原胶出厂前加入的填充油为对象。原库有 202 条 phr 为空，补得 2 条定量信息。另有 4 条原零油值与地区证据不匹配，移入单独复核组。下表按主表记录键互斥计数。

|状态|条数|判定及使用|
|---|---:|---|
|明确未充油|35|原记录有零值、Non-Oil 分组或明确声明。0 为目录意义上的未充油，不代表检测限为零。|
|已充油·有定量|61|60 条有直接 phr，1 条有质量百分数。保留油种及单位，未披露油种时留空。|
|已充油·用量待核|0|预留给有明确充油声明但未给含量的记录。本轮没有仅凭声明即可归入此类的未定量记录。|
|目录倾向未充油|84|厂家表中油列横线与充油组或正值对照。未见明确零值时保留空白，不能作为严格零油对照。|
|地区版本待核|4|Mitsui Chemicals 的 3092M、3092PM、3110M、9090M。全球版与中国记录组成有差异，全球版零油留在指标明细。|
|状态待核|116|无有效说明、证据不足或仅有经销目录横线。不能判断有无充油。|

### 关键证据

- [Keltan EMEA 手册第 2 页](https://www.lidorr.com/wp-content/uploads/2021/02/Arlanxeo-RPDM-Keltan.pdf#page=2) 中 4969Q 为 100 phr，外观 Clear。油种化学类别仍需确认。手册命名图中尾数 0 对应 0 至 10 phr，不能单凭尾号判为零。
- [Versalis Dutral TER 6235 数据表第 1 页](https://versalis.eni.com/assets/documents/versalis/it/portfolio/polimeri-e-intermedi/elastomeri/schede-tecniche/epdm/TDS%20Dutral%20TER%206235%202107.pdf) 报告石蜡油占商品质量 23%。若商品仅由油与干胶构成，按 100 × 23 / (100 − 23) 估算为 29.87 phr。与 [Dow NORDEL 6555 OE 的 23 phr](https://www.dow.com/documents/265/265-11001-01-nordel-epdm-product-selection-guide.pdf?iframe=true) 单位不同。
- [锦湖 KEP 目录](https://www.polychem.co.kr/resources/download/user/eng/documents/KEP_GradeTable_ENG02.pdf) 第 2 至 4 页与第 5 页分列普通和充油产品。[ExxonMobil 目录](https://www.exxonmobilchemical.com/-/media/project/wep/exxonmobil-chemicals/chemicals/products/epdm-rubber/vistalon_grade_slate_enpdf.pdf) 中 8800 为 15 phr，8800D 油栏为横线。牌号后缀须保留。
- [吉林石化经销表](https://www.wincircle.cn/productinfo/317503.html) 对 J-3092E 写明 20 phr，其他行没有同等声明。原库批量充油提示只作为复核记录保留。[Lion 产品页](https://www.lionelastomers.com/products/epdm/royalene-epdm-royaledge-epdm) 的脚注只用于有对应标识的产品。
- 优先向厂家索取一致产地、完整后缀、版本及批号的技术表、批次检验单或书面说明，询问填充油种类、含量、计量分母。测得总抽出物时，应先区分填充油与其他可抽出成分，不能直接写为充油量。

## 数据组织及局限

原始 326 条中排除 15 条 EPM，另列 7 条跨地区同号和 4 条同名规格冲突记录。保留原目录的 300 条主表口径，不能据此认定有 300 种独立聚合物。尤其是 Trilene CP 系列的第三单体未列，应核实材料类别。厂家名称按原库保留，地区代理、品牌及生产主体需按到货标签复核。

|CSV 名称|用途|
|---|---|
|grades / variants / identity|主表、11 条附表及身份核对关系。identity 还保留已合并旧键。|
|oil_review|逐条比较原油量、复核状态、依据、建议和链接。旧标签是审查线索。|
|observations|4,375 条分来源指标与复核说明。由记录键关联牌号，以来源编号关联资料。历史冲突值保留，不可重复计作多个样品。|
|sources / references|56 个资料索引及 193 条原汇总表关联链接。来源 1 为本地汇总表，其原始引用另列于 references，对应 SQLite 的 citations。原备注的 Sxx 属于旧表内部编号。|
|literature / literature_links|245 条文献及试片指标与 93 条牌号映射。未精确关联的记录仅供检索，不能强行归属某牌号。|

- 以记录键联表。原始字段中 ethylene_wt、diene_wt 为目录组成，mooney_value、mooney_ml、mooney_temp 分别为门尼读数、程序、温度。E/(E+P) 与全聚合物分母不可直接互换。“原表口径”表示沿用原资料，不保证分母已独立核实。跨温度、跨程序门尼值不直接排序。区间不取中点。
- 原表用途及新增提示共覆盖 161 条，表示资料建议，未做实物验证。区分生胶、混炼胶、硫化胶与其他试片。来源网页或 PDF 部分为历史版、镜像或经销商资料，本轮重点复核油量，未逐项重新验证所有性能或链接的持续可用性。
- [Trilene 原厂网页](https://www.lionelastomers.com/products/specialty-epdm/trilene-liquid-epdm) 核对 7 个牌号的 14 条乙丙比例记录，修正误指向 SK 的来源 48 为 3，保留原编号。DUTRAL K TER 4049 按来源 51 的单牌号表列示。未打包第三方 PDF 全文。
- 更新 CSV 后运行 `python tools/build.py` 重建网页和 SQLite。Excel 是发布时的静态快照，不随 CSV 自动更新。
