# 套件布局、版本与发布

## 1. 布局：一个套件根，路径全可配

套件根就是运行时根，不再依赖任何 Agent 的私有目录；`git clone` 或解压发布树到哪里，哪里就是真身。

| 路径 | 内容 |
|---|---|
| `mdkit` / `mdkit.py` / `mdkit_paths.py` | PATH 启动器 / 唯一入口 / 路径与配置解析 |
| `lib/<book>/` | 沉淀主体：`<主题>_chNN.py` + `_tests.py`；表型书另有 `_lookup.py` / `_anno.py` / `_index.py` / `_data/` |
| `bin/` + 同名 `.swift` | arm64 工具与源码：`chmap` `pdfsplit` `ocrbox` `ocrpdf` `renderall` `pdftextlayer` |
| `book/` | `book_prepare.py`（拆章总控 + `ERRATA`）、`assemble_sources.py` |
| `check/` | 验收器：`verify_table_cells` / `verify_drawing_lines` / `verify_numbers` / `span_check` / `index_diff` / `编号一致性` |
| `draw/`、`templates/`、`docs/` | 出图管线、计算书模板与离线 KaTeX、架构图 SVG |
| `skills/` | 两份 skill 的**唯一真源**；安装时链接/复制到 Agent 的 skills 目录 |
| `scripts/` | `build-release.sh` 发布树构建器与 shell 公共库 |
| `$MDKIT_BOOKS/<book>/` | 章节地图、handoff、进度、验收记录、快照、章知识（开发证据；发布树不带） |
| `dev/` | 本机开发辅助（不进发布树） |
| `VERSION` | 版本号唯一真源 |

路径解析顺序固定：**环境变量 → `~/.config/mechanical-kit/config.json`（或 `$MDKIT_CONFIG`）→ 家目录下的中性默认值**。

| 变量 | 含义 | 默认 |
|---|---|---|
| `MDKIT_HOME` | 套件根 | 当前套件根 |
| `MDKIT_WORKSPACE` | 用户项目/计算书根 | `~/mechanical-kit/workspace` |
| `MDKIT_KB` | 知识库根（含 `raw/assets`、`raw/sources`） | `~/mechanical-kit/knowledge` |
| `MDKIT_BOOKS` | 书证据工作区 | `$MDKIT_HOME/books` |
| `MDKIT_DESIGNER` / `MDKIT_ORG` | 标题栏署名 | `示例` / `示例单位` |
| `MDKIT_CHROME` / `CHROME` | 出图/PDF 用的 Chromium | 自动探测 |

`mdkit doctor` 打印最终解析结果；`mdkit config --set workspace=… kb=… books=…` 写配置。**先探路径再干活**；管理员动作（建目录、安装、改配置）先一行报落点与可逆方式，别不打招呼就地落盘。

### 安装到 Agent

```bash
git clone <repo-url> <kit-root>   # 或解开发布树
cd <kit-root> && ./install.sh     # 默认链接 skills + 把 mdkit 链接进 ~/.local/bin
```

- `./install.sh` 默认 `--target auto`：装到 `~/.agents/skills` 及本机已存在的 Agent skills 目录；`--target all|<目录>` 指定目标，`--copy` 复制而非链接，`--bin-dir` 改启动器目录，`--no-bin` 不装启动器，`--dry-run` 预演，`--force` 覆盖已存在项，`--uninstall` 卸载（只删本脚本建的链接/副本）。
- 脚本不联网、不写系统配置；已有同名目录/指向别处的链接会拒绝覆盖，除非 `--force`。
- 链接安装后改 `skills/` 立即生效；用 `--copy` 的副本需重跑安装更新。

## 2. 什么入库、什么不入库

判据只有一条：**重建成本**。分钟级能重出的不入库，人工核出来的必须入库。

| 入库 | 理由 |
|---|---|
| `lib/<book>/` 公式库、表字典、`_tests.py`、`_data/` | 人工核出来的，丢了重核几十小时 |
| `$MDKIT_BOOKS/<book>/` 章节地图、handoff、验收记录、`批N-快照.sha256`、章知识 | 证据链，回头证明「这一格当时核过」 |
| `bin/` + `.swift`、`book/`、`check/`、`scripts/`、`tests/` | 工具与验收器 |
| `draw/` 的 `gbdraw.py`、各章 `build.sh` / `chNN_figures.py` / `verify_all.py` | 出图管线源码，产物是派生物 |
| `templates/`（含离线 KaTeX）、`skills/`、`docs/` | 离线可跑、交付面 |

`.gitignore` 只放这些，**不要扩大**：

```gitignore
__pycache__/
*.pyc
.DS_Store
draw/**/*.png
draw/**/*.svg
draw/**/*.pdf
draw/**/*.html
draw/**/*.log
books/**/_split/
```

- `draw` 产物单章 `build.sh` 分钟级重出（看 `RESULT: PASS`）。
- `_split/` 用 `book_prepare.py --split-only` 秒级重建。
- 新的可展示示例放 skill 内的 `examples/`（如 `mechanical-homework/examples/worm-wheel-11-3/`），不要用 `draw/**` 渲染产物当仓库样例。
- **不要写成全局 `*.png` / `*.pdf`**：`templates/` 与未来入库的图表资源会被误伤；忽略规则按目录限定，需要的参照样例用 `!` 例外保留。
- 页图与 OCR 源不在仓库：在 `$MDKIT_KB/raw/{assets,sources}/<book>/`，单独备份（重渲 + 整册 OCR 半小时以上）。知识库是数据仓，仓库是代码/证据仓，别为「一个仓管全部」把它们拉进来。
- 原始 PDF 不进仓库：由用户自备并遵守版权。

## 3. 版本号与发版动作

- **版本号只有 `VERSION` 一个真源**（纯文本、不带 `v`）：`mdkit --version` 运行时读它，**不在代码里写死常量**；selftest 头部、`install.sh` 输出也读它。
- 仍需手写同步：Agent 插件清单里的 `plugin.json`、`README.md` 标题、`docs/architecture.svg` 的版本标注、`CHANGELOG.md`。改版本时一起 grep：`grep -rn "$(cat VERSION)" README.md docs/ skills/`，并同步改 `plugin.json`。
- `0.x.y` 语义：`0.x` = 未到 1.0，主流程可用但接口仍可能调整；0.1.0 起不再带 alpha 后缀。不要套 1.0 的兼容承诺。
- README 是门面，只当**路由**：每节回答一个读者问题，细节指向 `$MDKIT_BOOKS/<book>/` 状态文件或 skill `references/`，不搬证据、不重复表格。README 数字必须当天实测（子命令数、`mdkit test all` 收尾行、`git ls-files | wc -l`、`du -sh`）；正文数字后附「具体状态以状态文件为准」。

发版顺序（别换）：

1. 改 `VERSION` → 同步 `plugin.json`、`README.md` 标题、`docs/architecture.svg` 版本标注 → grep 旧版本残留。
2. 更新文档：README 版本节、`CHANGELOG.md` / 发版记录、受影响的手册数字。
3. 跑 `mdkit selftest` + 相关闸（如 `python3 lib/drawing/charter/check_charter.py`、`mutants.py`）全绿 → `git commit`。
4. 先推分支，再推 tag：`git push origin HEAD:main`，然后 `git tag -a v<版本> -m "…"` + `git push origin v<版本>`。顺序反了会出现「tag 指向 main 上不存在的提交」。
5. 构建发布树：`scripts/build-release.sh --go <空目录>`，必须看到 `RESULT: PASS`；需要时再克隆/解包回读验证。
6. 读回验证：`git ls-remote` 的 `refs/heads/main` 与 `refs/tags/v<版本>^{}` 哈希相同、`gh api repos/<o>/<r>/commits/main` 与本地 HEAD 相同、`gh repo view --json visibility`、`gh api repos/<o>/<r> --jq .license.spdx_id` 为 `MIT`。
7. 需要 GitHub Release 时：`gh release create v<版本> -R <owner>/<repo> --title "…" --notes-file …`，再 `gh release view v<版本> -R <o>/<r> --json tagName,isPrerelease,isDraft,targetCommitish,body` 逐项核（`targetCommitish` 是 `main`、节数符合预期；`gh release list --limit 3` 确认 Latest 落在新版本）。Release 正文按「相对上一版的变化 / 新增 / 接口与契约 / 文档 / 测试 / 已知限制 / 怎么开始 / 许可」写，已知限制不许省略。

发版约束：

- **推分支、推 tag、建 Release 都是对外动作**：本地可以提交/打 tag，push 与 release 先等用户明确授权。
- tag 必须指向 `main` 上真实存在的提交；已发 tag 不移动。唯一例外：同一发版轮内（推送后十几分钟内、尚无外部拉取）发现该版本自身有缺陷，可删了重指，并在发版记录里写明重指过。注意 `gh api git/refs/tags/<t> --jq .object.sha` 给的是 annotated tag 对象哈希，不是提交哈希；要剥一层或直接用 `git ls-remote <url> refs/heads/main 'refs/tags/v<版本>^{}'` 比两个哈希。
- Release 之后的纯文档修复走普通提交，不重指 tag；报告写明「main 比 tag 多 N 个文档提交」，下次 `0.x` 版本一并带上。
- 发布后发现「东西放错了家 / 内容不对」：本地撤，对外只补口径。不重指 tag、不改已公开历史；用 `gh release edit v<版本> --notes-file <整份正文>` 在「已知限制」节声明（`edit` 吃整份 notes，不是追加），改完读回 `prerelease` 与正文完整；撤掉的文件在**发布后的树**里验（API 返回 404、目录列表不再有、文件数与导出树一致）。不要在正文里悄悄删掉那句话装没发生。
- **改仓库可见性（private → public）必须等用户说出「公开仓库」**：任何「准备公开」的轮次都止步于「导出到临时目录 + 自检」，不建公开仓库、不改可见性、不发 release、不建镜像仓库。

## 4. 发布树：`scripts/build-release.sh`

```bash
scripts/build-release.sh /tmp/mk-release          # dry-run：列白名单 + 候选文件数，不写盘
scripts/build-release.sh --go /tmp/mk-release     # 真写盘 + 过闸；目标目录必须不存在
```

- 永远不 push、不改写 git 历史；开发证据 `books/`、`dev/`、`raw/`、`_split/` 永不复制。产物树是自包含、可安装的 skill 套件。
- **白名单**（只有这些能出去）：`skills/`、`mdkit`、`mdkit.py`、`mdkit_paths.py`、`VERSION`、`README.md`、`CHANGELOG.md`、`LICENSE`、`LICENSE-DATA`、`NOTICE`、`install.sh`、`.gitignore`、Agent 插件清单目录、`lib/`、`bin/`、`check/`、`draw/`、`templates/`、`docs/`、`book/`、`scripts/`、`tests/`。
- 文件清单来自 `git ls-files --cached --others --exclude-standard -- <白名单>`，被 ignore 的渲染物不进候选；**用白名单不用 rsync 排除表**：排除表漏一条就漏一条内容，白名单漏一条只会少带文件，闸 2 会直接报缺。
- 跳过 `books/`、`dev/`、`raw/`、`_split/`、`__pycache__`、`*.pyc`、`.DS_Store`、`handoff-*`、`*.log`、`*.bak`、`*.bak-before-*`；并剥离带配对注释标记的本机专属块（正则见脚本）。
- **闸 1 越界扫描**：禁止目录/文件名、带用户名的绝对路径、私有路径与标记串、>5MB 文件，任一命中 FAIL。**闸 2 必备文件**：入口、`VERSION`、`README`、`LICENSE`、`install.sh`、插件清单、两份 `SKILL.md`、至少一个章库。**闸 3 裸跑自检**：在目标树内（无 `books/`、无 `raw/`）跑 `PYTHONDONTWRITEBYTECODE=1 python3 mdkit.py selftest`；通过后清理 `__pycache__`，打印文件数/体积/版本，末行 `RESULT: PASS`，失败退出非 0。
- 闸 3 之后若还要 rsync/提交/推送，必须把发布脚本与后续动作写成同一条命令链并检查 `RESULT: PASS`（例：`bash ./scripts/build-release.sh --go <空目录> 2>&1 | grep -q 'RESULT: PASS' && …`），否则红树可能照样被推出去。
- 脚本坑：`set -euo pipefail` 下 `grep` 无命中返回 1 会误杀脚本（管道末加 `|| true`）；`[ 条件 ] && {…}` 在 `set -e` 下为零会中断（写 `if`）；自检会生成 `__pycache__`（`PYTHONDONTWRITEBYTECODE=1` + 收尾清理，否则文件数虚涨）；`--go` 目标已存在时直接拒绝，先删旧目录；批量改文件用 Python（`python3 - "$DEST" <<'PY'` + `os.walk`），别用 `while IFS= read -r -d '' < <(find …)`（可能一声不响跑 0 次），改完用 `grep -c` 复核命中数。

发布树回读（不只信本地导出）：

- 从远端 tarball 或 clone 解到临时目录，确认私有路径/标记串 0 命中、文件数与导出树一致；在干净树里裸跑 `mdkit selftest` 与 `./install.sh --dry-run`，能独立跑通才算自包含。
- 公开树没有作者私有路径与数据；`lib/**` 里「依据：`$MDKIT_BOOKS/...`」这类内部引用可保留为「作者核过」标记，验收器若需页图由用户自备（`--assets <根目录>` 可指定）。

## 5. 身份、隐私与夹具

- **身份字段**：标题栏与元数据里的作者姓名、学校/组织名必须是占位。`draw/gear_pipeline/gear_draw.py` 的 `identity(key)` 按顺序取值——环境变量 `MDKIT_DESIGNER` / `MDKIT_ORG` → 库外配置（`mdkit config --set designer=… org=…`）→ 都没读到才输出 `示例` / `示例单位`。新增第二个出图入口照这个三段式写，别写死。
- **夹具也会带实名**：`lib/drawing/charter/fixtures/*.svg` 是 golden 底图，标题栏 `data-role="title-grid"` 的文本节点用 `示例` / `示例单位`；从真实交付物拷来的底图都要查一遍标题栏。改完重跑 `mutants.py` 与 `check_charter.py`，以脚本本次实测结果为准（不把旧条数写死进文档）。
- **不要在任何仓库文件或发布树里写真实姓名、学校、账号、通知通道标识、邮箱或私有路径**。导出脚本的敏感串扫描只是兜底：**0 命中不算闸通了——先看它红过一次**（在临时树塞一个已知敏感串确认 FAIL 报出相对路径:行号，再删掉）；豁免只在真误报时逐条加，别预先加。敏感词表/配置放库外，不进仓库，也别把具体敏感串写进会导出的文档。
- 出图脚本默认值被替换后要抽查：`os.path.expanduser(...)` 这类路径若变成相对路径不会报错，只在没显式传参时静默跑偏；裸跑 selftest 通过不代表所有默认值成立。
- 缺可选依赖时要优雅降级：缺 Chromium 给出设置 `CHROME=` 的提示并返回非零（不要抛栈）；缺 fontTools 时字形规则单列「跳过(环境)」，既不算漏抓也不算通过。

## 6. 常用核对与新机恢复

```bash
mdkit doctor                          # 最终路径 + 解释器 + 工具可用性
mdkit paths                           # 代码引用的路径是否都可解析
mdkit selftest                        # 二进制 + 三本书断言 + gbdraw
mdkit test all                        # 双解释器全量断言
mdkit state <book> <lib_dir>          # 文档/快照/进度/契约/raw 对账
python3 skills/mechanical-book-deposit/scripts/verify_install.sh [kit-root]
git -C <kit-root> config core.quotepath false   # 中文路径不转义
git -C <kit-root> status --porcelain --ignored | grep '^!!' | wc -l
```

新机恢复：

1. 克隆仓库或解开 `build-release.sh` 产出的发布树，`./install.sh`；按需 `mdkit config --set` 或设 `MDKIT_KB` / `MDKIT_WORKSPACE` / `MDKIT_BOOKS`。
2. `bin/` 是 arm64 二进制；换 Intel 机用同名 `.swift` 重新 `swiftc` 编译。
3. 原始 PDF 自备；页图/OCR 源从知识库单独备份恢复（路径见 `references/<book>/book.md`）。
4. `mdkit selftest` 全绿、`./draw/ch08/build.sh` 出 `RESULT: PASS` 即可用。
5. 用符号链接安装时记住：运行时透明，但盘点/打包工具默认不跟随链接（`find` 要 `-L`、`du` 要 `-L`、`tar -h`），用 `verify_install.sh` 核对。

汇报给用户时给三样：套件绝对路径、新增项清单、以及「原有文件未动」的证据（`stat -f "%Sm %N"` 代表文件 + `find -newermt` 只命中新建项）。用户要的是「你没动别的东西」的证据，不是自我声明。

## 7. 写这些脚本时才踩到的坑

- **shell 里 `$VAR` 后紧跟中文标点必须写 `${VAR}`**：否则全角标点字节被当成变量名一部分，`set -u` 下直接 `unbound variable` 退出。写完扫一遍：`grep -n '\$[A-Za-z_][A-Za-z0-9_]*[^ -~]' *.sh`。
- **比路径一律比物理路径**：逻辑路径（含软链）与 `cd -P && pwd -P` 在 `$HOME` 带软链或外置盘时不等，标准布局会被误判成「已存在且不是链接」。落点判定用 `cd -P "$ENTRY" && pwd -P` 与真实根比较。
- **解释器别写死一个位置**：`python3.12` 的查找顺序写成 `~/.local/bin` → `/opt/homebrew/bin` → `/usr/local/bin` → `/usr/bin` → `PATH`；访客机器上只有一个解释器时，双解释器断言数约为一半，README 报数要注明。
- **测脚本分支用假 HOME，别在真身上试**：`HOME=/tmp/fh ./install.sh` 可安全跑完各分支；假 HOME 里别起 Chromium（会去钥匙串找 login，逐个进程弹窗），只跑纯 Python 检查。
- **别用 f-string 包 shell heredoc**：`f"""bash … <<'PY' … {expr} …"""` 会在发出前求值内部 `{}`，代码被截断且可能一条未执行；改普通拼接或独立 `.py` 文件，heredoc 用 `<<'PY'`。
- **SVG 架构图只提交源码**：`docs/architecture.svg` 保持可编辑源码，不提交渲染 PNG 快照（两份会漂移）。
- **`LICENSE` 必须是标准 MIT 正文的最后一行**：后面别附中文范围说明（会让许可证识别成 Other）；范围写进 `NOTICE`，发布后 `gh api ... --jq .license.spdx_id` 复核为 `MIT`。
