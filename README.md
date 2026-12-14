# 《把回忆放给你听》 — 私人音乐照片 URL 管理服务

25 岁生日礼物实体音乐收藏卡的长期可维护静态 URL 管理服务，部署于 GitHub Pages。

- **10 张实体收藏卡 / 20 个固定入口**：`music/01/`–`music/10/`（写入 NFC 芯片）与 `video/01/`–`video/10/`（印刷为实体二维码）。
- **零依赖原生实现**：纯 HTML / CSS / JavaScript / JSON，每个入口均为独立静态 `index.html`，直接刷新不报 404，不依赖任何后端或框架。

## 目录结构

```text
our-memory/
├── index.html             # 收藏卡总目录页
├── .nojekyll              # 关闭 Jekyll 处理
├── robots.txt             # 降低搜索引擎收录概率
├── links.json             # 唯一资源配置文件（更新链接只需改这里）
├── assets/
│   ├── style.css          # V4 珍珠白 × 莓果红唱片收藏风格样式
│   └── player.js          # 防缓存加载、HTTPS 校验与多模式分发逻辑
├── scripts/
│   ├── build.py           # 根据 links.json 生成 20 个静态入口与首页
│   ├── validate.py        # 校验配置、路径、HTTPS 安全与凭据卫生
│   └── generate_qr.py     # 生成印刷级 PNG (>=1000px) 与 SVG 二维码并解码验证
├── music/01..10/index.html
└── video/01..10/index.html
```

## 日常更新音乐 / 视频链接（无需重印二维码或重写 NFC）

1. 编辑根目录下的 `links.json`，填入对应编号的 `musicUrl` 或 `videoUrl`（**必须为合法 `https://` 地址**）。
2. 根据资源类型明确指定 `musicMode` 或 `videoMode`：
   - `"redirect"`：自动跳转至外部音乐、飞书或视频页面（保留手动打开按钮，不强行 iframe 嵌入飞书）。
   - `"page"`：跳转至交互式网页（如第 10 张的 25 岁生日故事书）。
   - `"audio"`：在当前页内使用原生播放器播放直链音频（支持手机端手动点击播放）。
   - `"video"`：在当前页内使用原生播放器播放直链视频（支持手机端手动点击播放）。
   - 当链接为 `null` 或 `enabled: false` 时，自动展示「这段回忆正在准备中。」占位页。
3. 运行校验并提交推送：

```bash
python3 scripts/validate.py
git add links.json
git commit -m "chore: update memory links"
git push origin main
```

> 若修改了曲目标题、歌名或歌手名，请先运行 `python3 scripts/build.py` 同步更新静态页面的初始文本。

## 隐私与安全边界

- GitHub Pages 公共仓库与 `links.json` 均为**公开可访问**。
- **切勿**在仓库中提交私人照片、婚纱照、语音祝福、未授权音乐文件、Access Token 或带私密密钥的 URL。
- 飞书等外部资源请在飞书侧自行配置访问权限；`robots.txt` 与 `noindex` 仅降低搜索引擎收录概率，**不等同于访问鉴权**。

## 未来迁移至自有域名（零重印方案）与回滚指南

本项目所有前端相对路径均通过 `<meta name="our-memory-root">` 动态解析，**不硬编码 `github.io`**。未来购买自有域名并迁移至 EdgeOne Pages / Cloudflare Pages / 自建服务器时：

1. **保持逻辑路径不变**：将本项目直接部署到新域名根目录，确保 `https://<your-domain>/music/01/` 至 `https://<your-domain>/video/10/` 全部可正常访问（HTTP 200）。
2. **保留原 GitHub Pages 作为永久兼容跳转层**：
   - **切勿删除** `jing-jiu/our-memory` 仓库，也不要关闭 GitHub Pages。
   - 在已验证新域名全部 20 个入口可访问后，将本仓库 `links.json` 中的 `musicUrl` / `videoUrl` 统一指向对应的新域名地址（`musicMode` / `videoMode` 设为 `"redirect"`），即可让所有已印刷二维码与已写入 NFC 的旧地址无缝转发至新域名，**完全不需要重新印刷**。
3. **快速回滚**：
   - 如新域名或新托管平台出现故障，只需在 GitHub 仓库执行 `git revert HEAD && git push origin main`，1–2 分钟内即可恢复原 GitHub Pages 直接提供服务。
