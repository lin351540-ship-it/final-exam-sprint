package cn.qimo.reader.shell;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.util.Base64;
import android.view.View;
import android.view.Window;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import org.json.JSONObject;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.HashMap;

public final class CourseActivity extends Activity {
    private static final String PAGE = "https://appassets.androidplatform.net/course/index.html";
    private static final int FILE_PICKER = 21, SAVE_DOCUMENT = 22, IMPORT_PROGRESS = 23;
    private static final int MAX_PROGRESS = 8 * 1024 * 1024, MAX_EXPORT = 48 * 1024 * 1024;
    private WebView web;
    private ValueCallback<Uri[]> chooser;
    private boolean saving;

    @Override public void onCreate(Bundle previous) {
        super.onCreate(previous);
        saving = previous != null && previous.getBoolean("saving");
        web = new WebView(this);
        boolean night = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                == Configuration.UI_MODE_NIGHT_YES;
        web.setBackgroundColor(Color.parseColor(night ? "#0E1526" : "#FFFFFF"));
        applySystemBars(night);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setBlockNetworkLoads(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setSupportMultipleWindows(false);
        settings.setSupportZoom(true);
        settings.setBuiltInZoomControls(true);
        settings.setDisplayZoomControls(false);
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                if (request.isForMainFrame() && PAGE.equals(request.getUrl().toString())
                        && "GET".equals(request.getMethod())) {
                    try {
                        return new WebResourceResponse("text/html", "UTF-8", 200, "OK",
                                localHeaders(),
                                getAssets().open("course.html"));
                    } catch (IOException error) {
                        return new WebResourceResponse("text/plain", "UTF-8", 500, "Missing course",
                                null, new ByteArrayInputStream("课程未打包，请重新生成并安装。".getBytes(StandardCharsets.UTF_8)));
                    }
                }
                return new WebResourceResponse("text/plain", "UTF-8", 403, "Blocked",
                        null, new ByteArrayInputStream(new byte[0]));
            }

            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                if (request.isForMainFrame() && request.hasGesture()) openBrowser(request.getUrl());
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> result,
                                                       FileChooserParams params) {
                if (chooser != null) chooser.onReceiveValue(null);
                chooser = result;
                try {
                    startActivityForResult(params.createIntent().addCategory(Intent.CATEGORY_OPENABLE), FILE_PICKER);
                } catch (RuntimeException error) {
                    chooser = null;
                    result.onReceiveValue(null);
                    message("无法打开系统文件选择器。");
                }
                return true;
            }
        });
        web.addJavascriptInterface(new ReaderActions(), "QimoAndroid");
        setContentView(web);
        web.loadUrl(PAGE);
    }

    private static Map<String, String> localHeaders() {
        Map<String, String> headers = new HashMap<>();
        headers.put("Content-Security-Policy", "frame-src 'none'; worker-src 'none'");
        headers.put("Cache-Control", "no-store");
        return headers;
    }

    private File pendingExport() {
        return new File(getCacheDir(), "pending-export");
    }

    @Override protected void onSaveInstanceState(Bundle state) {
        state.putBoolean("saving", saving);
        super.onSaveInstanceState(state);
    }

    private void message(String text) {
        Toast.makeText(this, text, Toast.LENGTH_SHORT).show();
    }

    @SuppressWarnings("deprecation")
    private void applySystemBars(boolean dark) {
        Window window = getWindow();
        if (window == null) return;
        int bg = Color.parseColor(dark ? "#0E1526" : "#FFFFFF");
        window.setStatusBarColor(bg);
        window.setNavigationBarColor(bg);
        View decor = window.getDecorView();
        int flags = decor.getSystemUiVisibility();
        if (dark) {
            flags &= ~View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
        } else {
            flags |= View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
        }
        decor.setSystemUiVisibility(flags);
    }

    private void openBrowser(Uri uri) {
        if (!"https".equals(uri.getScheme()) || uri.getHost() == null || uri.getUserInfo() != null
                || "appassets.androidplatform.net".equalsIgnoreCase(uri.getHost())) return;
        Intent intent = new Intent(Intent.ACTION_VIEW, uri).addCategory(Intent.CATEGORY_BROWSABLE);
        try {
            startActivity(intent);
        } catch (RuntimeException error) {
            message("请先安装可打开 HTTPS 链接的浏览器。");
        }
    }

    private void startSave(String name, String mime, String encoded) {
        if (saving) {
            message("请先完成当前文件保存。");
            return;
        }
        saving = true;
        new Thread(() -> {
            try (FileOutputStream output = new FileOutputStream(pendingExport())) {
                output.write(Base64.decode(encoded, Base64.DEFAULT));
            } catch (IOException | IllegalArgumentException error) {
                runOnUiThread(() -> finishSave("无法准备导出文件。"));
                return;
            }
            runOnUiThread(() -> {
                Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT)
                    .addCategory(Intent.CATEGORY_OPENABLE).setType(mime).putExtra(Intent.EXTRA_TITLE, name);
                try {
                    startActivityForResult(intent, SAVE_DOCUMENT);
                } catch (RuntimeException error) {
                    finishSave("无法打开系统文件选择器。");
                }
            });
        }, "qimo-export").start();
    }

    private void finishSave(String notice) {
        pendingExport().delete();
        saving = false;
        if (notice != null) message(notice);
    }

    private void writeDocument(Uri uri) {
        new Thread(() -> {
            String notice = "文件已保存。";
            try (FileInputStream input = new FileInputStream(pendingExport());
                 OutputStream output = getContentResolver().openOutputStream(uri, "wt")) {
                if (output == null) throw new IOException("Missing document stream");
                byte[] buffer = new byte[32768];
                for (int size; (size = input.read(buffer)) != -1;) output.write(buffer, 0, size);
            } catch (IOException | SecurityException error) {
                notice = "保存失败，请再试一次。";
            }
            String result = notice;
            runOnUiThread(() -> finishSave(result));
        }, "qimo-save").start();
    }

    private void importProgress(Uri uri) {
        new Thread(() -> {
            try (InputStream input = getContentResolver().openInputStream(uri);
                 ByteArrayOutputStream bytes = new ByteArrayOutputStream()) {
                if (input == null) throw new IOException("Missing backup stream");
                byte[] buffer = new byte[16384];
                for (int size; (size = input.read(buffer)) != -1;) {
                    if (bytes.size() + size > MAX_PROGRESS) throw new IOException("Backup too large");
                    bytes.write(buffer, 0, size);
                }
                String text = new String(bytes.toByteArray(), StandardCharsets.UTF_8);
                runOnUiThread(() -> web.evaluateJavascript(
                    "restoreAndroidCapsule(" + JSONObject.quote(text) + ")", null));
            } catch (IOException | SecurityException error) {
                runOnUiThread(() -> message("无法读取这份进度备份文件。"));
            }
        }, "qimo-import").start();
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        Uri uri = result == RESULT_OK && data != null ? data.getData() : null;
        if (uri != null && !"content".equals(uri.getScheme())) uri = null;
        if (request == FILE_PICKER && chooser != null) {
            ValueCallback<Uri[]> callback = chooser;
            chooser = null;
            callback.onReceiveValue(uri == null ? null : new Uri[]{uri});
        } else if (request == SAVE_DOCUMENT) {
            if (uri == null) finishSave(null);
            else writeDocument(uri);
        } else if (request == IMPORT_PROGRESS && uri != null) {
            importProgress(uri);
        }
    }

    public final class ReaderActions {
        @JavascriptInterface public void setSystemBarTheme(boolean dark) {
            runOnUiThread(() -> {
                applySystemBars(dark);
                if (web != null) web.setBackgroundColor(Color.parseColor(dark ? "#0E1526" : "#FFFFFF"));
            });
        }

        @JavascriptInterface public void openExternal(String url) {
            if (url != null && url.length() <= 2048) runOnUiThread(() -> openBrowser(Uri.parse(url)));
        }

        @JavascriptInterface public boolean copy(String text) {
            if (text == null || text.length() > 500_000) return false;
            ClipboardManager clipboard = getSystemService(ClipboardManager.class);
            if (clipboard == null) return false;
            runOnUiThread(() -> clipboard.setPrimaryClip(ClipData.newPlainText("期末复习官", text)));
            return true;
        }

        @JavascriptInterface public String readProgress() {
            return getPreferences(MODE_PRIVATE).getString("progress", "");
        }

        @JavascriptInterface public boolean storeProgress(String json) {
            return json != null && json.length() <= MAX_PROGRESS
                && getPreferences(MODE_PRIVATE).edit().putString("progress", json).commit();
        }

        @JavascriptInterface public void chooseProgress() {
            runOnUiThread(() -> {
                Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT).setType("*/*")
                    .addCategory(Intent.CATEGORY_OPENABLE);
                try {
                    startActivityForResult(intent, IMPORT_PROGRESS);
                } catch (RuntimeException error) {
                    message("无法打开系统文件选择器。");
                }
            });
        }

        @JavascriptInterface public void save(String name, String mime, String encoded) {
            if (name == null || mime == null || encoded == null || name.length() > 175
                    || name.contains("/") || name.contains("\\") || mime.length() > 150
                    || encoded.length() > MAX_EXPORT * 4 / 3) {
                runOnUiThread(() -> message("导出文件超过大小限制或文件名无效。"));
                return;
            }
            runOnUiThread(() -> startSave(name, mime, encoded));
        }
    }
}
