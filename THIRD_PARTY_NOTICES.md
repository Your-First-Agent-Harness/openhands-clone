# 第三方署名与研究来源

## 主要研究对象

- 名称:OpenHands(前身 OpenDevin)
- 仓库:https://github.com/All-Hands-AI/OpenHands
- 许可证:MIT License
- 研究 pin:tag `0.62.0`(Python 架构最后一版;D0 于 2026-11-28 核验该 tag 含完整 `openhands/` Python 包)
- 关系:本项目为独立净室实现,未复制其源码;仅学习架构、事件协议与接口契约

## MIT License 要点

保留版权声明与许可声明即可,无 copyleft。harness-py 自身代码以 MIT 许可发布(见 LICENSE)。

## 依赖 SBOM-lite

Day 1 骨架仅开发依赖(pytest、ruff);运行时依赖随路线图逐步引入(pydantic、fastapi、httpx 等),逐项登记。

| 依赖 | 版本 | 许可证 | 用途 | 引入日 |
|---|---|---|---|---|
| pytest(dev) | 待 lock | MIT | 测试 | D1 |
| ruff(dev) | 待 lock | MIT | lint | D1 |
