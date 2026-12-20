# Exports

Both editions use the Netscape bookmark HTML format and contain the same URLs and folder structure. Choose the language you want to see in your bookmark manager.

- [English](research-engineering-bookmarks-public-en.html)
- [简体中文](research-engineering-bookmarks-public.html)

## Import the file

Use **Download raw file** on the GitHub file page and save it with its `.html` extension. Then use your browser's desktop import menu.

| Browser | Import menu |
| --- | --- |
| Chrome | **Bookmarks and lists → Import bookmarks and settings**. Choose the saved HTML file. [Google Help](https://support.google.com/chrome/answer/96816) |
| Edge | **Settings → Profiles → Import browser data**. Select the HTML bookmark-file option. [Microsoft Support](https://support.microsoft.com/en-us/edge/import-your-favorites-and-passwords-in-microsoft-edge) |
| Firefox | In the bookmarks library, choose **Import and Backup → Import Bookmarks from HTML**. [Mozilla Support](https://support.mozilla.org/en-US/kb/import-bookmarks-html-file) |
| Safari on Mac | Use the **File** menu to import browsing data from a file. Menu wording varies by Safari version. [Apple Support](https://support.apple.com/guide/safari/ibrw9ffa6d10/mac) |

The file targets the bookmarks bar. If your browser creates an import folder, move the numbered categories inside it to the bar. Importing both editions into one profile can create duplicates.

If your browser has no HTML import option, open the downloaded file as a webpage, follow any link, and bookmark that site individually.

## 简体中文

[简体中文 HTML](research-engineering-bookmarks-public.html)和[英文 HTML](research-engineering-bookmarks-public-en.html)包含相同的链接和目录结构。打开 GitHub 文件页面后，点 **Download raw file** 保存 `.html` 文件，任选一版导入。

- **Chrome**：书签和清单 → 导入书签和设置 → 选择 HTML 文件。
- **Edge**：设置 → 个人资料 → 导入浏览器数据 → 收藏夹或书签 HTML 文件。
- **Firefox**：管理书签 → 导入和备份 → 从 HTML 导入书签。
- **macOS Safari**：在「文件」菜单中选择从文件导入浏览数据，菜单文字可能随版本变化。

文件已标记收藏夹栏。如果浏览器另建了导入文件夹，把里面的编号目录移到收藏夹栏即可。同一配置文件中导入两版可能产生重复书签。

如果浏览器没有 HTML 导入选项，可以直接打开文件，点击所需网站并逐个收藏。

## Maintainers

Regenerate both editions from `data/public-sources.json` and `data/labels.en.json` with:

```bash
python -B scripts/build_public_bookmarks.py
```

Do not commit raw browser exports here unless they have been filtered for public release. Raw exports often contain private folders, account-specific URLs, local context, and personal browsing patterns.
