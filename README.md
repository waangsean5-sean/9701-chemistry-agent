# EasyPaper Downloader

这个脚本用于自动下载 EasyPaper 网站上的 PDF 试卷。

## 智能化学助教 (Chemistry Agent)

这是一个基于 Streamlit 和 OpenAI 的智能化学助教，能够回答 CIE 9701 化学问题。

### 快速启动

1.  **安装依赖**：
    ```bash
    pip install -r requirements.txt
    ```

2.  **配置 API Key**：
    在项目根目录下创建 `.env` 文件，并填入您的 OpenAI API Key：
    ```
    OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx
    ```

3.  **运行应用**：
    ```bash
    streamlit run app.py
    ```

### 部署指南 (Streamlit Community Cloud)

如果您想让学生通过网页访问此应用，最简单的方法是使用 **Streamlit Community Cloud**：

1.  **上传代码到 GitHub**：
    *   创建一个新的 GitHub 仓库。
    *   将本项目的所有文件上传到该仓库。
    *   确保仓库中包含 `requirements.txt` 和 `app.py`。
    *   **重要**：不要上传 `.env` 文件到 GitHub（包含敏感 Key）。您需要在部署平台的后台配置环境变量。

2.  **部署应用**：
    *   访问 [share.streamlit.io](https://share.streamlit.io/) 并登录。
    *   点击 "New app"。
    *   选择您的 GitHub 仓库、分支 (main) 和主文件路径 (`app.py`)。
    *   点击 "Advanced settings" -> "Secrets"，输入您的 API Key：
        ```toml
        OPENAI_API_KEY = "sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx"
        ```
    *   点击 "Deploy"。

3.  **分享链接**：
    *   部署成功后，您会获得一个类似 `https://9701-chemistry-agent.streamlit.app` 的网址。
    *   将此链接发送给学生即可使用（支持手机和电脑访问）。

## 原始功能：EasyPaper Downloader


确保你已经安装了 Python 3。

安装依赖库：
```bash
pip install requests cryptography
```

## 使用方法

运行爬虫脚本：
```bash
python3 crawler.py
```

脚本会自动：
1. 从 `CAIE|AS and A Level|Chemistry (9701)` 目录开始。
2. 遍历所有年份和季节的文件夹。
3. 下载所有的 PDF 文件到 `downloads/` 目录中。

## 注意事项

- 脚本会自动创建 `downloads` 文件夹。
- 下载过程中可能会遇到部分年份（如 2011）无法访问的情况（403 Forbidden），脚本会跳过这些错误并继续下载其他文件。
- 下载全部文件可能需要较长时间，请耐心等待。
