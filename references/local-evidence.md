# 本地资料扫描与课堂出处

日常从课程目录的「原件」读取，也可以显式指定资料目录或投递包。输入原件仅用于读取，索引与续跑状态写在课程目录。第一次扫描时可用以下入口核验资料，读完点题与缺口后再制作书稿。

    python scripts/workflow.py "<课程目录>" scan --from-dir "<资料目录>"
    python scripts/workflow.py "<课程目录>" scan --from-inbox "<投递包.zip>"
    python scripts/workflow.py "<课程目录>" build --from-dir "<资料目录>" --content "<书稿.json>"
    python scripts/workflow.py "<课程目录>" scan-status

`scan` 和 `build` 共用扫描流程。前者只入库并报告，后者还会生成总册。先读 `scan_digest` 指向的 `scan-digest.json`。扫描后 `brief` 也会返回绝对路径。按以下顺序筛选。

- `teacher_points` 保留转写、笔记等候选的原句、来源、时间或位置与分类。先核实录音，再核实笔记。其中 pdf_candidate 只是待核对的 PDF 提示，不要将一般讲义或教材的关键词直接认定为老师点名。`scan-run.json` 只为部分录音候选附加 `evidence.hits` 搜索结果。
- `pdfs` 提供书签树、逐页字数、含图标记、状态和按关键词密度排序的 `top_pages`。结合 `evidence-search` 定位正文。只对命中页与识图页调用 `evidence-page`，禁止逐页盲调。
- `images` 列出已入库原图的 `source_id`、位置和素材 ID。PDF 含图标记只表示页上有图，按需提取和登记后才能作为原图绑定。

候选来自“必考、会考、不考、考试重点”等明确用语，仍要回听上下文，区分考题、排除范围和转述。搜索候选只是补证线索。读完一页也不能直接宣称已阅读整份资料或已纳入整本书。

## 扫描 PDF

已有 PyMuPDF 时逐页读取原生文字并记录 PDF 物理页码和目录书签。最多三个独立进程并发提取。原生文字达到 80 个有效中文字符或词元且无明显乱码时，跳过装饰大图触发的整页 OCR。无文字、明显乱码或文字不足且含大图时进入 OCR 队列，常规分辨率 160 DPI。大图中还含关键标注时可加 `--force-ocr` 强制全页识别。整页 OCR 结果会补到原有文字后，小图和原页继续保存在原件中。若只有内置 Python 解析器，能读出的文字仍会入库，扫描区域保留待核对状态。

本地安装有 PyMuPDF 和所需 Tesseract 语言数据时，给 `scan` 或 `build` 加 `--ocr-data <tessdata目录> --ocr-languages chi_sim+eng`。也可通过 `QIMO_OCR_DATA` 和 `QIMO_OCR_LANGUAGES` 指定。扫描器不联网获取语言数据，语言、内容或解析器改变会重新计算缓存。低清文字、表格和图中标注要核对原页。

    python scripts/workflow.py "<课程目录>" evidence-search "热液蚀变分带"
    python scripts/workflow.py "<课程目录>" evidence-search "岛弧与热液"
    python scripts/workflow.py "<课程目录>" evidence-search "第 20 页" --source "<资料来源ID>"
    python scripts/workflow.py "<课程目录>" evidence-page "<资料来源ID>" 20 --neighbors 1 --out "<课程目录>/核对原图"
    python scripts/workflow.py "<课程目录>" ingest-file "<课程目录>/核对原图/<来源ID>-p20.png"

`evidence-search` 支持中文、书签标题和指定来源的物理页码。弱命中时尝试拆词扩查，PDF 命中附前后页状态与摘录。`evidence-page` 可输出当前页及相邻页，保留整页图版与标注。用原图命令入库后，可在书稿中用返回的素材 ID 绑定识图题，引用原 PDF 和页码。原件更换后应先重跑扫描再取图。扫描器会保守标记无法识别的页，手写、纯矢量图和小扫描区仍需人工核对。

## 录音与转写稿

1. **优先秒读现成转写**：若同目录已有与录音同名的 `.srt`、`.vtt`、`.transcript.json`、`.transcript.txt`、`.transcript.md`、`.txt` 或 `.md`，直接秒读入库，零耗时。
2. **新电脑全自动零配置转写（默认开启，禁止弹窗询问用户）**：若无同名转写稿，`workflow.py scan` 会自动调用内置 `scripts/auto_asr.py`（基于 `sherpa-onnx` + 阿里开源 `SenseVoice-Small INT8 ONNX` ~228MB + `PyAV` 内置解码，**无需系统预装 `ffmpeg`，无需 API Key，无需手工配环境变量**）。全新电脑首次遇到音频时自动走国内高速镜像（清华/阿里 PyPI + `hf-mirror.com`，失败自动切海外源）缓存到 `~/.qimo-asr/` 并立即完成带时间戳分段转写入库；同一电脑第 2 次起永久纯离线秒转。仅在彻底断网且无本地缓存时自动跳过并标记为待补转写，绝不卡死流程。
3. **可选自定义模型兼容**：若用户显式设置了 `--asr-model <本地CTranslate2目录>` 或 `QIMO_ASR_MODEL`，仍兼容调用本地 `faster-whisper`；若需在纯离线测试中禁用自动自举，可设环境变量 `QIMO_DISABLE_AUTO_ASR=1`。

## 续跑与数值

`scan-status` 按资料列出页或音频段状态。`scan-run.json` 记录本次实际抽字页、OCR 尝试与产出页、转写稿读取段数、本地转写尝试与完成段数、命中缓存条目和写入索引条目。PDF 每批最多 20 页由主进程统一提交 SQLite 事务，重跑会复用已完成页段并重试失败页段。更换同名原件或提取配置后重新扫描受影响资料。工作区 SQLite 内保留历史资料以便审计，检索默认排除已被替换的扫描来源。
