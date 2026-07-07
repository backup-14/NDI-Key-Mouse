# GitHub 上传步骤

本文件夹 `E:\NDI-Key-Mouse-GitHub` 是**专门用于上传 GitHub 的干净副本**，  
不会修改原来的 `E:\NDI-KEY-MOUSE` 项目。

---

## 一、文件夹里有什么

| 文件 | 说明 |
|------|------|
| `ndi_key_mouse.py` | 主程序 |
| `requirements.txt` | 依赖 |
| `start.bat` / `build.bat` / `package-release.bat` | 启动与打包脚本 |
| `installer/` | 一键安装脚本 |
| `README.md` | 项目说明（GitHub 首页显示） |
| `.gitignore` | 排除 venv、dist 等大文件 |

**不包含：** venv、dist、build、release、exe（这些需在本地自行打包）

---

## 二、在 GitHub 网站创建仓库

1. 打开 https://github.com/new
2. 登录你的 GitHub 账号
3. 填写：
   - **Repository name**：例如 `ndi-key-mouse`
   - **Description**：键盘鼠标 Overlay for TriCaster
   - 选择 **Public** 或 **Private**
   - **不要**勾选 "Add a README"（本地已有）
4. 点击 **Create repository**

创建后会看到仓库地址，例如：
```
https://github.com/你的用户名/ndi-key-mouse.git
```

---

## 三、在本机上传（PowerShell）

在 PowerShell 中依次执行：

```powershell
cd E:\NDI-Key-Mouse-GitHub

git init
git add .
git commit -m "Initial commit: NDI Key Mouse Overlay for TriCaster"

git branch -M main
git remote add origin https://github.com/你的用户名/ndi-key-mouse.git
git push -u origin main
```

> 把 `你的用户名/ndi-key-mouse` 换成你实际创建的仓库地址。

---

## 四、首次 push 可能需要登录

GitHub 现在不支持密码 push，需要以下方式之一：

### 方式 A：浏览器登录（推荐）

执行 `git push` 时若弹出登录窗口，用 GitHub 账号授权即可。

### 方式 B：Personal Access Token

1. GitHub → Settings → Developer settings → Personal access tokens
2. 生成 Token（勾选 `repo` 权限）
3. push 时密码处粘贴 Token

---

## 五、以后更新代码

修改 `E:\NDI-Key-Mouse-GitHub` 内文件后：

```powershell
cd E:\NDI-Key-Mouse-GitHub
git add .
git commit -m "更新说明"
git push
```

---

## 六、从原项目同步到新文件夹

若你在 `E:\NDI-KEY-MOUSE` 里继续开发，想同步到 GitHub 副本：

```powershell
Copy-Item E:\NDI-KEY-MOUSE\ndi_key_mouse.py E:\NDI-Key-Mouse-GitHub\ -Force
# 其他改动的文件同理复制
```

然后再执行 git add / commit / push。

---

## 七、可选：安装 GitHub CLI 后一键创建

若以后安装了 [GitHub CLI](https://cli.github.com/)：

```powershell
cd E:\NDI-Key-Mouse-GitHub
gh auth login
gh repo create ndi-key-mouse --public --source=. --remote=origin --push
```

---

## 常见问题

**Q: 为什么不上传 exe？**  
A: exe 体积大且会随代码变化，应在 Releases 里单独发布。源码仓库只放 `.py` 和脚本。

**Q: 如何发布 exe 给用户下载？**  
A: GitHub 仓库 → Releases → Create a new release → 上传 `NDI-Key-Mouse-Setup.zip`
