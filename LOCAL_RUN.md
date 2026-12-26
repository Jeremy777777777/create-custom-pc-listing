# Customization 本地输入与交付

使用 [当前执行入口](references/current-workflow.md) 选择 Listing、图片或两者。在 GitHub 检出当前提交，或下载 Drive 当前工作流目录并保留其中的 `WORKFLOW_VERSION.json`、模板、脚本与相对路径。

## 输入

提供完整产品 ID、站点、所需输出和一份本地产品工作目录。完整 Excel 工作目录包含当前 `product-facts.json`、`research-ledger.json`、`reference-audit.json`，以及这些文件引用的已核实来源。用 [完整 Draft 入口](references/listing-draft-generation.md) 把手头的产品资料整理成这个结构。只有产品 ID 时，需要能查到对应产品事实的 ERP 或已核实来源。图片任务附产品原图和适用的品牌／素材授权，并按当前入口选择生产分支。

## 运行与检查

在工作流目录中使用 Python 和 `scripts/requirements.txt` 所列的依赖。每次使用一个独立、可清理的产品工作目录。

```bash
python -m pip install -r scripts/requirements.txt
python scripts/listing_draft.py plan --product "<input folder>" --output "<new worklist.json>"
python scripts/listing_draft.py build --product "<input folder>"
python scripts/listing_draft.py verify --product "<input folder>"
```

`build` 在产品工作目录生成 Research Review、Listing Draft、两份核对摘要、候选说明和版本清单。图片任务使用适用的生产与验收步骤，将本地图稿与证据留在同一专用工作目录。根据已验证的范围交付 [对应的 Drive 角色目录](references/google-drive-delivery.md)。

图片任务先按[逐张出图计划](references/listing-gallery-plan.md) 准备产品 brief。每次规划和审阅都要通过 Sheets API 或 Drive 连接器读取并校验 Google Drive 的[图片索引](references/listing-image-reference-library.md)。用 `python scripts/listing_gallery_plan.py --brief <gallery-brief.json> --output <gallery-plan.json>` 为本次图位自动选参考，再进入对应系列的制作与验收。

## 最终交付到公司 Drive

不涉及查图的本地步骤可以在没有 Drive 登录的环境中完成。需要正式交付时，由已有公司 Drive 连接的执行者上传本次成果，按项目的产品目录和角色保存，读回核对文件名、字节哈希和父目录，再返回 Drive 链接。上传核对成功后清理本次专用临时目录中的下载和生成副本。保留使用者提供的原始输入、原版模板和日常项目目录。上传失败时保留本次待交付文件以便重试。
