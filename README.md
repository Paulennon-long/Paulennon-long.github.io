# Paul’s Blog

[博客](https://paul.loc.cc/) · [查看发布状态](https://github.com/Paulennon-long/Paulennon-long.github.io/actions)

## 用 Obsidian 写文章

第一次使用时，克隆本仓库，已有本地副本就先运行 `git pull --ff-only`。在 Obsidian 中将这个仓库作为单独的库打开。请把私人笔记放在其他库里，公开仓库的提交记录也能被看到。

在 `posts/` 下新建 `tree-recursion.md`，文件从第一行开始这样写：

```markdown
---
title: 我是怎么理解树递归的
date: 2026-12-23
tags: [CS61A, Python]
---

这里开始写正文。

## 我当时的判断

写下自己的推理和验证过程。
```

在仓库根目录执行以下命令，换成自己的文件名。

```sh
git add -- posts/tree-recursion.md
git diff --cached
git commit -m "发布树递归笔记"
git push origin main
```

GitHub Actions 会测试、构建并发布。示例文章的地址为 `https://paul.loc.cc/posts/tree-recursion.html`。如果更新没有出现，先查看 Actions 中最新一次 Publish blog 的结果。

## 写作约定

- 直接放在 `posts/`，不递归读取子目录。文件扩展名用小写 `.md`。英文版放到 `en/posts/`，用相同文件名或 slug 自动配对。单语文章的语言切换链接指向另一语言首页。
- 日期用 YYYY-MM-DD。也可以直接用 `2026-12-23-我的笔记.md` 作文件名，第一行写 `# 我的笔记`，省略整个属性区。日期仅用于排序，未来日期也会立即发布。
- 标题依次取 title、开头的一级标题、文件名。首页展示第一个标签。可用 description 指定摘要。
- 地址默认跟随文件名。可用 slug 固定地址，建议使用英文小写和短横线。hello 保留给开站文章。下划线开头的文件和设置了 `draft: true` 的文章跳过构建，但提交的草稿仍可在 GitHub 看到。
- 使用标准 Markdown，关闭 Obsidian 的 Wiki 链接。图片放在 `assets/images/`，中文文章引用 `![说明](../assets/images/example.png)`，英文文章用 `../../assets/images/example.png`。记得同时提交图片。整个 assets 目录会公开。
- 支持代码围栏、表格和删除线。Obsidian 插件语法、双链、嵌入笔记和原始 HTML 不会按 Obsidian 的方式渲染。

## 维护

`_build.py` 复用两种语言的 index.html、posts/hello.html 和 feed.xml 作为模板与初始内容。请保留这些文件。站点地图以 sitemap.xml 为基础扩展。只有生成的 _site 目录会部署，无需手动修改首页列表或提交生成物。依赖版本与自动测试见 [.github/workflows/pages.yml](.github/workflows/pages.yml)。
