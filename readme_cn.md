# 兼学英语与其他外语的普职差距：来自欧盟高中的跨国证据

[English](readme.md)

## 1. 研究内容与交付范围

研究指标为**同一学年**兼学英语和至少一门其他现代外语的学生占比。欧盟统计局分别发布分语种和分门数的汇总人数。研究据此推算两者交集的上下界，比较普教（ISCED 34）和职教（ISCED 35）。RQ1–2 考察不同经济水平下的差距变化和水平，RQ3 比较课程要求，RQ4 将差距分解为英语修读和英语学习者兼学两项贡献。结果反映汇总层面的关联和算术关系，无法据此推断学生个人轨迹、语言能力或因果效应。

275 组候选国家与学年记录中保留 22 国的 135 组配对（270 条项目记录），覆盖 2014–2024 年结束的学年。在人均 GDP 为欧盟均值 75% 至 100% 的范围内，拟合普职差距始终为正。同时区间排除差距缩小 20 个百分点，仍容许两个方向的变化。比较端点和幅度界限在查看初步估计后选定。普教必修年限较长与较大差距相关。英语学习者兼学率差异的贡献大于英语修读率差异的贡献。

**离线使用从第 5 节开始。** 论文统计所需的处理后输入均已收录。第 4 节的可选重建需要外部原件。仓库不附论文文件或已渲染的图表。

## 2. 仓库结构

```text
.
├── readme.md / readme_cn.md
├── requirements.txt
├── code/
│   ├── run.py, common.py, sources.csv, acquire.py
│   ├── rebuild.py, data_build.py, gdp_link.py, language_audit.py, scope.py
│   ├── volumes.py, policy.py, fields.py, stages.py
│   ├── analysis.py, bounds.py, magnitude.py, simultaneous.py, diagnostics.py
│   ├── linear.py, economy.py, institution.py, primary.py, diagnose.py
│   ├── verify_numerical.py, income.R, checks.R
│   ├── tables.py, curves.py
│   └── figures/  (fig*.py, _style.py, paperfig.mplstyle)
├── data/
│   ├── audit.csv, named_counts.csv, questionnaire_scope.csv
│   ├── gdp.csv, clv_volume.csv
│   └── policy_rules.csv, matched_pairs.csv, fields.csv
└── results/
    ├── stages.csv, estimates.csv, joint_evidence.csv
    ├── coverage_grid.csv, income_support.csv, applicability.csv
    ├── income_weights.csv, gdp_envelope.csv, policy_ecdf.csv
    ├── leave_country_out.csv
    └── verification/  (linear_program_check.csv, R_crosscheck.csv, R_errors.csv)
```

`data/` 保存筛选后的输入和核查字段，`results/` 保存既有数值结果。CSV 使用 UTF-8 编码并带表头。配对键为 `geo,time`，项目记录另加 `isced11`，经济数据键为 `geo,year`。空白可能表示缺失或不适用。请勿把缺报人数填为零。`run.py` 在本地创建 `build/`，存放输出、缓存和临时文件。重复运行会替换相应的生成文件。

## 3. 运行环境

在本目录的 POSIX shell 中运行命令。已在 Linux、Python 3.12.3 下测试。pip 环境使用 NumPy 1.26.4、pandas 2.1.4、SciPy 1.11.4、openpyxl 3.1.2 和 Matplotlib 3.8.4。请保持断言开启。

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --index-url https://pypi.org/simple -r requirements.txt
```

- 图中使用中文标签和非交互式 Agg 后端。请安装 Noto Sans SC 常规体和粗体以及 fontconfig（`fc-match`），或设置 `FIGURE_CHINESE_FONT` 指向本地中文字体文件。替换字体可能改变排版。
- `checks` 需要基础 R（实测 `Rscript` 4.3.3）。线性规划使用 SciPy HiGHS。仅从原件重建时需要 Poppler `pdftotext`（实测 24.02.0）和 Excel 读取库。无需 LaTeX、GPU、训练权重或 API 密钥。

## 4. 原始来源与可选重建

[code/sources.csv](code/sources.csv) 列出所需的 43 个外部文件，包含精确请求网址、获取时间（2026 年 12 月 13 日）和 SHA-256。逐条下载 `url` 的原始响应，跟随重定向，按对应的 `file` 路径保存到**仓库外的同级目录** `../raw/`。其中六项带有子目录前缀，需创建 `../raw/deepening/`。保留文件字节、查询参数和文件名。例如，第一条响应应保存为 `../raw/lang01_english.json`。塞浦路斯网址以 .xlsx 结尾，但当时返回的是 PDF，文件名为 `cy_uoe.pdf`。该目录只放清单中的快照。

| 来源与版本 | 相对 ../raw/ 的文件 | 范围与字段 |
|---|---|---|
| Eurostat UOE, 2026-11-25 | `lang01_english.json`, `lang01_all.json`, `lang02_number.json`, `lang03_mean.json` | [lang01](https://doi.org/10.2908/educ_uoe_lang01) 英语人数、各语种人数及总人次，[lang02](https://doi.org/10.2908/educ_uoe_lang02) 年龄 TOTAL 和 n_lang，[lang03](https://doi.org/10.2908/educ_uoe_lang03) 人均门数。年度 NR 人数、可得的 PC 百分比、value/status、geo、time、isced11。英语和门数表始于 2013 年，明细和人均门数始于 2014 年，均截至 2024 年。 |
| Eurostat UOE 元数据 | `language_footnotes.xlsx`，27 份 `??_uoe*.pdf` | Footnotes 工作表和 25 国问卷，比利时和西班牙各有分列文件。核查第 2.2 题和累计统计口径。 |
| 世界银行 WDI, 2026-11-11 | `wdi_gdp.json`, `wdi_gdp_EUU.json` | [NY.GDP.PCAP.PP.KD](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD)，2021 年不变国际元/人，2010–2024 年。ISO3、date、value 和 EUU。EL 对应 GRC。 |
| Eurostat [nama_10_pc](https://doi.org/10.2908/nama_10_pc), 2026-12-10 | `estat_gdp_pps.json`, `deepening/volumes.json` | B1GQ，现价人均 PPS 及 EU27_2020 指数，2010–2024 年。2020 年参考价人均欧元链量及增长百分比，2010–2023 年。 |
| Eurostat UOE, 2026-12-07 | `enrs04_vet.json`, `deepening/fields.json` | [enrs04](https://doi.org/10.2908/educ_uoe_enrs04) 在校总数，2013–2024 年。[enra03](https://doi.org/10.2908/educ_uoe_enra03) ED35 分专业人数，2014–2024 年。两性合计、NR、iscedf13 和标记。 |
| Eurydice | `deepening/mobility2016.pdf`, `deepening/mobility2019.pdf`, `deepening/mobility2023.pdf`, `eurydice2023_ba.pdf`, `deepening/key2017.pdf` | 《高等教育流动性记分牌》图 2.3 覆盖 2015/16、2018/19、2022/23 学年。2023 年外语教学报告图 B6 覆盖 2021/22 学年。2017 年报告图 B8 用于核查斯洛伐克分类冲突。 |

请注明 Eurostat 来源并遵循其[再利用条件](https://ec.europa.eu/eurostat/help/copyright-notice)。原数据清单记录 WDI 指标采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，请注明世界银行来源及加工内容。各出版物适用自身条款。能够访问来源不代表获得原件再分发权。

```bash
python -s -B code/run.py sources --raw ../raw
python -s -B code/run.py rebuild --raw ../raw
python -s -B code/run.py stats --rebuilt
python -s -B code/run.py checks --rebuilt
python -s -B code/run.py tables --computed
python -s -B code/run.py figures --computed
```

`sources` 离线校验本地哈希。`rebuild` 再次校验后解码 JSON-stat 和 WDI，提取脚注，核查边际人数，推算上下界，连接 GDP、问卷、课程与专业数据，并逐对计算分解结果。上述八份数据和中间核查 CSV 写入 `build/rebuilt/data/`，逐对结果写入 `build/rebuilt/results/stages.csv`。`track_audit.csv`、`language_audit.csv`、`policy_sources.csv` 等中间文件按需生成。`--rebuilt` 选择重建输入。在此模式下，R 核验还会从处理后人数推算边界和分解量。

在线接口和附件可能更新或失效。精确重建需要取得记录中的版本。检查更新后的响应后，使用 `python -s -B code/run.py rebuild --raw ../raw --allow-revised` 可允许哈希变化，程序会提示变动并保留对样本和字段结构的检查。缺文件仍会停止。新版输入可能无法通过这些检查或与存档结果的比对。复现论文样本可直接使用第 5 节。

## 5. 离线复现

从存档结果直接生成图表，执行以下两条命令。

```bash
python -s -B code/run.py tables
python -s -B code/run.py figures
```

从仓库内的逐对边界和分解结果复算统计量，按下列顺序运行。独立验算可选。

```bash
python -s -B code/run.py stats
python -s -B code/run.py checks
python -s -B code/run.py tables --computed
python -s -B code/run.py figures --computed
```

| 步骤 | 输入与输出 |
|---|---|
| `stats` | 读取 `data/` 和 `results/stages.csv`，沿用 `results/estimates.csv` 的行标签和顺序。拟合回归、逐国删除后重估、检验假设、构造绘图序列，并与存档的九份 CSV 核对（绝对容差 1e-7）。见 `build/stats/estimates.csv`、`joint_evidence.csv`、各模型数表、权重和删国结果。`build/stats/stages.csv` 存放汇总统计，`results/stages.csv` 存放逐对结果。 |
| `checks` | 在相同输入选项的 `stats` 之后运行，使用处理后语种人数、经济权重和统计结果。向 `build/stats/` 写入 `linear_program_check.csv`、`R_crosscheck.csv` 和 `R_check.csv`。 |
| `tables` | 读取 `results/` 下的 `estimates.csv` 和 `applicability.csv`，加 `--computed` 则读取 `build/stats/`。在 `build/tables/` 生成表 1、S1、S2A、S2B、S3–S5 共七份 CSV。以文本方式查看可保留末尾零。 |
| `figures` | 输入目录的选择同上。向 `build/figures/` 输出六张图，每张有 PDF、600 dpi PNG 和 SVG 三种格式。可修改 `code/figures/` 中的相应脚本和共享样式。 |

## 6. 论文图表对应关系

除另列文件外，按 [estimates.csv](results/estimates.csv) 中的 `id` 查找。`n,G` 为配对数和国家数，`lo,hi` 为估计上下界，`se_lo,se_hi` 为两端标准误，`ci90_*` 和 `ci95_*` 为置信区间两端。比例以百分比计，差距、贡献、变化及相应区间以百分点计。`p_raw` 和 `p_adj` 为原始和校正 p 值。`tables.py` 列出各表行序。表 S4A 不展示检验。S4B 的两项比例差为 `english_gap` 和 `conditional_gap`。S5B 用 `fine_coverage` 和 `fine_joint_stage` 表示标准化后贡献，加 `_raw` 后缀表示调整前贡献。S4B 的两项比例差和相应区间保留三位小数。CSV 用 e 表示科学记数法。

| 论文条目 | 数据、计算与读数 |
|---|---|
| 表 1 | 依次为 `difference_main`、`at75_main`、`at100_main`、`H2`、`H3`。估计范围 [−0.57, 5.72]、[31.06, 38.87]、[34.20, 40.87]、[26.23, 38.03]、[19.29, 26.89]。校正 p = 0.0114、0.0145、0.0031、0.0448、0.0219。 |
| 图 1、表 S1 | `fig1_income.py`、`analysis.py`、`magnitude.py`、`curves.py`。a 合并 `income_weights.csv` 中的权重，纳入权重变号点，并在对数尺度上插值同时置信界，结果见 `gdp_envelope.csv`。b–c 和 S1 使用 `difference_*`、`at75_*`、`at100_*`，S1 另用 `step10_*`。后缀为 `main`、`preterm3`、`equal_country`、`estat_pps`。主分析变化区间 [−17.43, 24.01]。S1 表注使用变化行的 `p_adj_plus20` 和 `p_bundle`，最大联合 p = 0.0182。 |
| 图 S1、表 S2A、补充材料第 1 节 | `figS1_income_diagnostics.py`、`diagnostics.py`。a–b 使用 `coverage_grid.csv` 和 `income_support.csv`。c–d 使用 `applicability.csv` 中的 `original_E_and_counts`（K=0）、`relax_notes`（筛除跨学年口径后人数相容的 148 对）、`balanced_max`（至少连续 5 年中配对数最多的完整区段，2019–2024 年、48 对、8 国）和 22 条 `delete_*`。平衡样本未校正 95% 区间 [−27.07, 34.07]。删去 BG、FI、LU 后缩放联合 p > 0.10（0.1569、0.1076、0.1034）。`removed_leverage` 为年内对数 GDP 变异份额。`BG2024_*` 给出 66.94–75.89%、9.81–40.24% 和 26.70–66.08 个百分点。 |
| 图 S2、表 S2B | `figS2_economic_scales.py`、`economy.py`、`institution.py`。a 沿用 S1 的 +10% 尺度及 95% 同时区间。b 使用 `H1a*`、国家和学年固定效应，保留有重复观测的 19 国 132 对，使用链量、WDI、国家等权或剔除跨越断点的国家（111/16）。2.66% 尺度为 exp（年度对数变化绝对值的中位数）− 1，按 25 国 2012–2022 年 WDI 计算。c 使用 `H1b*`，比较同类课程制度下 GDP 高 10% 的情况（108/20）。七个逐项 90% 区间均在 ±5 个百分点内。等价检验取两个单侧 p 值中的较大值。 |
| 图 2、表 S3 | `fig2_institutions.py`、`institution.py`。a 和 c 使用 `H2`、`H2_exact`（43/18）和 `H2_country`。后缀 `_level1` 和 `_level0` 对应共同学年和 GDP 分布下的拟合差距。无后缀行为直接组间差，主分析区间 [3.41, 58.24]。b 使用 `curves.py` 生成的 `policy_ecdf.csv`，分别计算上界、下界不高于每个阈值的记录占比。 |
| 图 3、表 S4–S5 | `fig3_decomposition.py`、`stages.py`、`fields.py`。a–b 使用 `english_g/v` 和 `conditional_g/v`（将 g/v 替换为相应方向）、`gap`、`coverage`、`joint_stage`、`H3`。总差距 33.22–39.99，两项贡献 6.37–7.14 和 26.26–33.44。c 使用 `*_country`、`coverage_first` 与 `joint_second`、`coverage_second` 与 `joint_first`。`excess_E_first` 和 `excess_Q_first` 的最大 p = 0.0218。d 使用 `fine_excess_raw`、`fine_excess`、`fine_excess_shift`。调整后 CI90 [1.63, 34.97]、CI95 [−1.17, 37.62]、p = 0.0673。直接变化 CI95 [−6.67, 5.01]。 |
| 图 S3、表 S3 和 S5 相关说明 | `figS3_influence.py`、`diagnose.py`。a 比较 `H2`、`overlap_mandate`（位于同学年另一组 GDP 范围内，81/18）、`close_mandate`（同学年最近 GDP 的比值 ≤1.10，58/18）。b–c 使用 `leave_country_out.csv`。H2 的 20 次删国中有 5 次区间含零（CZ、LU、PL、PT、RO）。H3 的 22 次区间均高于零，最大原始 p = 0.0138。 |

## 7. 方法与存档输出

- **筛选与求界。** `data_build.py` 排除 IE 和 MT，以十分之一人为精度核查人数，比例容差为 0.0500001 个百分点，采用 b/d/m/u 标记和编码脚注（`note_risk`）。`language_audit.py` 核查总人次、人均门数和单语名额相容性。`scope.py` 排除瑞典跨学年累计序列。`audit.csv` 的 `eligible` 选择主样本，`inclusion` 给出最先触发的排除类别。后缀 g/v 对应普教/职教。N 为在校人数，E 为英语人数，Z、A、S、M 依次为零门、至少一门、恰好一门、至少两门人数。由 `named_counts.csv` 中无标记的单列非英语人数 C 计算 K = Σ max(0,C−M)，排除 OTH 和 UNK。`other_singles_min` 保存 K。`L_new,U_new` 保存 100 × max(0,E−S+K)/N 和 100 × min(E,M)/N。差距下界取普教下界减职教上界，上界反向取界。
- **经济拟合。** 学年结束年 t 使用 t−2 年 GDP 或 t−4 至 t−2 年几何均值，分别除以对应欧盟汇总值。`z_wdi,z_pre3,z_pps` 为对数比除以 log(1.1)。模型含学年固定效应。100% 减 75% 直接采用乘数 log(4/3)/log(1.1)。对变化检验 −20 个百分点，对水平检验零。`simultaneous.py` 固定使用原 Bonferroni 比较数 92（80 个标量比较加 12 个合取命题）。联合 p 取三个校正值的最大值。S2A 使用 min(1,92 × 最大原始 p)。
- **课程。** `policy.py` 对报告编码并核查页面文本。从 2016、2019、2022、2023 年中选择最近且相差不超过一年的记录，等距取较早者。未分类记录排除。108 对中 43 对同年、65 对邻年。`mandate=1` 表示普教同时必修至少两门外语的最低年限更长（54/9 对 54/11）。职教规定主要覆盖能衔接高等教育的路径。未观察到同一国家转换课程组别。模型纳入组别指标、人均 GDP 对数和学年固定效应。
- **分解。** 令英语份额 e=E/N、兼学份额 j、q=j/e，`stages.components` 计算四个端点组合。A=50(e_g−e_v)(q_g+q_v)、B=50(q_g−q_v)(e_g+e_v)，以百分点计。直接对 B−A 求界。[stages.csv](results/stages.csv) 保存逐对极值及两种替换顺序的结果。S5B 由 `detail_ok` 选择专业层级和在校人数核对相符的 17 国 101 对。F041、F1013、F1015 分别为商务管理、酒店餐饮、旅游休闲。份额按 10 × 人数/TOTAL 记录。以每年职教学生合并人数计算参照份额，标准化后按样本学年分布平均。
- **推断。** 默认配对等权，国家等权时各国总权重相同。`bounds.py` 和 `linear.py` 先合并对比权重，再按正负取界。逐国删除 jackknife 标准误配合自由度 G−1 的 t 分布。`primary.py` 和 `diagnose.py` 对 H1a/H1b/H2/H3 作 Holm 校正。`joint_evidence.csv` 的 `holm_main` 采用 0.05 标准。`holm_conjunction` 和 `holm_extended` 对各设定最大 p 值校正，采用 0.10 标准，后者增加断点和专业核验。扩展 p = 0.0663、0.0672、0.0672、0.0673。S4 的两项比例差和两项贡献单独作 Holm 校正。

研究使用确定性统计方法，无训练集和测试集划分、随机种子、预测模型训练、算法基准比较或消融实验。上游单列语种求界和四端点分解已隔离到 `rebuild`。**本轮直接沿用这两项已有输出，未重新运行这两个过程。**

## 8. 复现核对与限制

- 43 个本地来源哈希均一致。只读检查覆盖 275 对记录的 24 列键、人数和 GDP 字段，以及 GDP、链量、问卷编码、课程规则、匹配和专业筛选。未测试完整原件重建、修订版模式、在线下载，也未重新人工判读地图和脚注。
- 在系统环境和全新 pip 环境均运行了下游统计、制表和绘图。63 条估计和另外八份结果文件在 1e-7 容差内一致。系统 Matplotlib 3.6.3 和 Noto Sans SC 从存档输入生成的六份 PNG 与论文 PNG 逐字节一致。3.8.4 从复算统计生成的图片在文件层面有差异，绘图数值输入一致。跨环境排版不保证完全相同。
- **共 69 行、389 个表格数据单元格中有一处显示差异。** S1 的 `at75_estat_pps` 原始 p 值印为 0.000129。原端点结果为 0.000129578253847179，与存档和复算一致，保留六位小数应为 0.000130。校正 p 仍为 0.0119。其余 388 个单元格在统一数学记号后一致。文献实例属于引用背景，未纳入本文估计。
- 线性规划核对 24 个端点（四种设定 × slope10、at75、at100 × 两端）。基础 R 从固定配对结果核对 12 项经济对比和 25 项学校比较。三者最大绝对差分别低于 3e-13、3e-8 和 2e-12。`results/verification/R_errors.csv` 的历史误差可追溯补充材料所述 29 项比较及约 1.23e-8 的最大差异。其中四项来自青年调查，包含最大误差项（`Y18-24_linked`）。这四项仅保留误差记录，青年调查延伸未纳入本次分析或复算。
