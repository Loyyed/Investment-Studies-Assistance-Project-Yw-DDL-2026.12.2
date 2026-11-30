# 成员四议题分支交付 Version4

2026-11-29。当前提交为阅读整合和补证说明的待团队审核稿，研究基线main `0bf17e2075ce700edf698cfcad60d4274a1a42fa`，成员一来源`63fc83d`，成员二候选`f570438`。成员三新交付未定位；D1/D2未作答；最终11.12窗口桥未完成。

[报告与离线阅读说明](../../../../../报告留存处/柏楚电子证券投资图册11.26新版Version4/READMEVersion4.md) · [问题处置表](问题处置表Version4.md) · [待选方案](对应成员核对单Version4.md)

## 重建和检查

在仓库根目录，使用Python3.10+及本目录固定依赖，运行：

```powershell
python -m pip install -r docs/collaboration/members/lihuiyang/member4_readerVersion4/requirementsVersion4.txt
python -X utf8 docs/collaboration/members/lihuiyang/member4_readerVersion4/rebuildVersion4.py
python -X utf8 docs/collaboration/members/lihuiyang/member4_readerVersion4/verify_staticVersion4.py
```

重建实际调用既有11.26的adoption、第三轮build、第四轮build与finalize；中间目录留在`.local/`。导出只含阅读成品、图表、模型与数值底表、可复用生成源及必要交接；不添加PDF、私人会话、签署或机器运行状态。输入主分支已有原件只作为读取输入，不复制入新交付。

浏览器复验使用Node.js、Playwright及Edge/Chromium，运行本目录`verify_readerVersion4.cjs`，可用`BROWSER_EXECUTABLE`指定浏览器。原始浏览器记录和截图输出到忽略的`.local/`；共享检查说明另行汇总实际结果。

待团队审核后再决定后续采用、正式报告与main合并。本次推送不执行上述关口。
