# Android 双端生成

## 一次性准备生成环境

1. 在实际运行 Skill 命令的机器准备 Python 3.10+、JDK 17+、Android SDK Platform 35 与 Build-Tools 35.0.0。用官方 sdkmanager 安装 "platforms;android-35" "build-tools;35.0.0"，接受所属许可证。设置 JAVA_HOME 为 JDK 根目录，并设置 QIMO_ANDROID_SDK 为 SDK 根目录。Windows、Linux 和 macOS 使用各自 SDK 的 aapt2 和 zipalign。签名由同一 Build-Tools 中的 apksigner.jar 执行。本机已有合适版本可直接复用。
2. 在生成账户的私有持久目录准备签名配置。默认读取 ~/.qimo-android/signing.json，也可以由环境变量 QIMO_ANDROID_SIGNING_CONFIG 指向受保护的绝对路径。签名目录要在课程目录、Skill、任何同步或分享目录之外。Windows 只给生成账户和系统保留必要 ACL。类 Unix 用 chmod 700 限制目录访问。
3. 用同一生成账户执行 python scripts/android_release.py init-signing --config <私有目录>/signing.json。命令一次生成 course.p12、password 和 signing.json。把三份文件一起加密备份到受控介质，保留原目录权限；恢复时校验证书 SHA-256。不同机器接手同一发行时，应恢复同一签名身份。文件和口令仅由本地工具读取，生成和排错时无需在聊天里粘贴。
4. AI Agent 从「技能」导入新版 Skill ZIP。配置变量须对执行 Skill 命令的进程可见。使用隔离执行环境时，在该环境内提供受控 SDK/JDK 和私有签名配置，或在有权限的本机生成环境运行同一正式入口。学生手机安装成品 APK，无需 SDK、JDK、Python 或账户。

## 生成与交付

运行 python scripts/workflow.py <课程目录> build [--content <内容数据文件>]。默认按顺序返回 HTML、已验证签名的 Android APK。以 JSON 的 files 为附件清单，以 android 字段为本次 APK 状态。正式书稿的题型和质检闸门照常启用。可用 --html-only 明确只出电脑版。

- 成功时把电脑 HTML 和 Android APK 都作为交付文件。APK 内 assets/course.html 与该 HTML 字节相同。export --kind study-pack 导出本次匹配的 HTML、APK 和可选学习记录。
- APK 失败仍保留 HTML。android.status 为 failed，message 说明问题，files 不含旧 APK。修好工具或签名配置后在原课程目录重跑 build。历次 APK 以版本号命名，避免把旧包当成新结果。签名配置准备好后可用官方 apksigner verify --verbose --print-certs 检查签名。
- 课程身份保存在 manifest.json。已有课程首次迁移时沿用原目录的浏览器身份，新课程首次生成独立身份。续编、移动和备份应带上 manifest.json 与课程工作目录。同课 APK 沿用包名和签名，以单调增加的 versionCode 覆盖更新。另课建独立课程目录，各自首次生成身份。旧 APK 一般不可用不同证书覆盖安装。
- Android 安装后打开课程图标。断网可阅读、做题、标星、划高光和导出；学习进度会保存在该课应用中，首页可点「继续上次学习」。卸载会清除该应用数据，换设备前在「保存与备份」选择保存进度，再在同课应用或 HTML 里选择恢复。Android 通过系统文件选择器读写你指定的文件。
- Android 点「✦ 问 AI」先在本地填好提问词。只有你选定 AI 站点后才会尝试在系统浏览器打开官网。官网需要网络，是否粘贴与发送由你操作。
- Android 需要 Android 8.0+（API 26）和新版系统 Android WebView。APK 无网络权限或通用存储权限，课程页由内置 HTTPS 源加载，禁止 file/content URL 和第三方网页在课程 WebView 中执行。第三方 AI 由系统浏览器打开。

## 从源码重建壳

包内 android/CourseActivity.java 对应 android/classes.dex。执行 python scripts/android_release.py build-shell，使用同一 JDK 和 SDK 重新生成 DEX。正常课程生成直接用 ZIP 内的 DEX，无需重新编译壳。签名工具及私有密钥由生成环境单独准备。

[Android 本地 WebView 资源](https://developer.android.com/develop/ui/views/layout/webapps/load-local-content) · [SDK 命令行工具](https://developer.android.com/tools) · [apksigner](https://developer.android.com/tools/apksigner)
