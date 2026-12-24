package com.oreki.deepyboy.harness;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.TextView;

import java.io.BufferedInputStream;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Enumeration;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/**
 * 小鲸童 Live2D 单页面验收器（仅测试用途）。
 *
 * - WebView 中加载的本体是 DSH Go 伙伴小屋的 index.html/scene.js/stage.js/stage.css
 *   及 App 自带的 Cubism runtime（资源原样复用，不改 DSH Go 源码）。
 * - 页面通过 https://appassets.androidplatform.net/ 的请求由 shouldInterceptRequest
 *   从 APK assets 或应用私有目录读取；不访问外网，不申请 INTERNET 权限。
 * - 导入：Android 文件选择器选一个只含 character/ 的作者 Live2D ZIP（或裸模型 ZIP），
 *   解到 filesDir/character/ 并生成 index.json；ADB 测试可预先放 filesDir/import.zip。
 */
public class MainActivity extends Activity {
    private static final String TAG = "DeepyLive2DHarness";
    private static final String HOST = "appassets.androidplatform.net";
    // 固定白天，免得设备时钟触发夜间困倦，干扰动作和参数对比。
    private static final String BASE = "https://" + HOST + "/app/index.html?hour=12";
    private static final int REQ_PICK = 0x51A7;
    private static final long MAX_TOTAL = 400L * 1024L * 1024L;
    private static final int MAX_FILES = 4000;
    private static final Set<String> DATA_EXT = new HashSet<String>();
    static {
        Collections.addAll(DATA_EXT, ".json", ".moc3", ".png", ".jpg", ".jpeg", ".webp", ".wav", ".mp3", ".txt", ".md");
    }

    private WebView webView;
    private final Handler ui = new Handler(Looper.getMainLooper());
    private volatile String lastError = "";
    private volatile String lastImport = "";
    private ValueCallback<Uri[]> pendingCallback;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        FrameLayout root = new FrameLayout(this);
        webView = new WebView(this);
        root.addView(webView, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        TextView pageError = new TextView(this);
        pageError.setVisibility(View.GONE);
        pageError.setTextColor(0xFFFFFFFF);
        pageError.setBackgroundColor(0xFF10203A);
        pageError.setPadding(24, 24, 24, 24);
        root.addView(pageError, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        setContentView(root);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        s.setMediaPlaybackRequiresUserGesture(false);
        if (android.os.Build.VERSION.SDK_INT >= 26) {
            s.setSafeBrowsingEnabled(false);
        }
        webView.setBackgroundColor(0xFF0C1A33);
        webView.addJavascriptInterface(new Bridge(), "AndroidHarness");
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onConsoleMessage(android.webkit.ConsoleMessage m) {
                Log.i(TAG, "console " + m.messageLevel() + ": " + m.message() + " @" + m.sourceId() + ":" + m.lineNumber());
                return true;
            }
        });
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                return serve(request.getUrl());
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                Log.i(TAG, "page finished " + url);
                if (!lastError.isEmpty() && !"".equals(lastError)) {
                    // 只用于 logcat，不影响正常页面。
                    Log.w(TAG, "last import/error: " + lastError);
                }
            }

            @Override
            public void onPageStarted(WebView view, String url, android.graphics.Bitmap favicon) {
                pageError.setVisibility(View.GONE);
            }

            private void showPageError(String detail) {
                Log.e(TAG, "main page error " + detail);
                pageError.setText("无法加载验收器舞台：" + detail);
                pageError.setVisibility(View.VISIBLE);
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (request.isForMainFrame()) showPageError(error.getErrorCode() + " " + error.getDescription());
            }

            @Override
            public void onReceivedHttpError(WebView view, WebResourceRequest request, WebResourceResponse error) {
                if (request.isForMainFrame()) showPageError("HTTP " + error.getStatusCode());
            }
        });

        // ADB 自动化测试入口：push 一个 ZIP 为 files/import.zip，下次启动自动导入。
        File pending = new File(getFilesDir(), "import.zip");
        if (pending.isFile()) {
            try {
                importZipFile(pending);
                lastImport = "pending zip imported";
            } catch (Exception e) {
                lastError = friendly(e);
                Log.e(TAG, "pending import failed", e);
            } finally {
                //noinspection ResultOfMethodCallIgnored
                pending.delete();
            }
        }
        webView.loadUrl(BASE);
    }

    private static String friendly(Throwable t) {
        String m = t.getMessage();
        return (m == null || m.isEmpty()) ? t.getClass().getSimpleName() : m;
    }

    private boolean hasModel() {
        File d = new File(getFilesDir(), "character");
        File idx = new File(d, "index.json");
        if (!d.isDirectory() || !idx.isFile()) return false;
        File[] fs = d.listFiles();
        if (fs == null) return false;
        for (File f : fs) {
            if (f.getName().toLowerCase(Locale.ROOT).endsWith(".model3.json")) return true;
        }
        // models may be in subdirs (index.json lists them)
        try {
            String s = readSmall(idx);
            return s.toLowerCase(Locale.ROOT).contains(".model3.json");
        } catch (Exception e) {
            return true;
        }
    }

    private static String readSmall(File f) throws IOException {
        InputStream in = new FileInputStream(f);
        try {
            java.io.ByteArrayOutputStream out = new java.io.ByteArrayOutputStream();
            byte[] b = new byte[8192]; int n;
            while ((n = in.read(b)) > 0 && out.size() < 4 * 1024 * 1024) out.write(b, 0, n);
            return out.toString("UTF-8");
        } finally { in.close(); }
    }

    private void js(final String script) {
        ui.post(new Runnable() { @Override public void run() {
            if (webView != null) webView.evaluateJavascript(script, null);
        }});
    }

    private final class Bridge {
        @JavascriptInterface public void log(String msg) {
            String s = msg == null ? "(null)" : msg;
            if (s.length() > 12000) s = s.substring(0, 12000) + "…";
            Log.i(TAG, s);
        }
        @JavascriptInterface public void pickZip() {
            ui.post(new Runnable() { @Override public void run() { openPicker(); } });
        }
        @JavascriptInterface public boolean hasModel() { return MainActivity.this.hasModel(); }
        @JavascriptInterface public String lastImportError() { return lastError == null ? "" : lastError; }
        @JavascriptInterface public String lastImportInfo() { return lastImport == null ? "" : lastImport; }
    }

    private void openPicker() {
        try {
            Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
            i.addCategory(Intent.CATEGORY_OPENABLE);
            i.setType("*/*");
            i.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"application/zip", "application/x-zip-compressed", "application/octet-stream"});
            startActivityForResult(i, REQ_PICK);
        } catch (Exception e) {
            lastError = friendly(e);
            js("window.harnessOnImportError && harnessOnImportError(" + quote(lastError) + ")");
        }
    }

    private static String quote(String s) {
        if (s == null) return "''";
        return "'" + s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ").replace("\r", " ") + "'";
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != REQ_PICK) return;
        Uri uri = (data != null && resultCode == RESULT_OK) ? data.getData() : null;
        if (uri == null) { js("window.harnessOnImportError && harnessOnImportError('未选择 ZIP')"); return; }
        final Uri chosen = uri;
        new Thread(new Runnable() { @Override public void run() {
            File tmp = new File(getFilesDir(), "import_tmp.zip");
            InputStream in = null; OutputStream out = null;
            try {
                in = getContentResolver().openInputStream(chosen);
                if (in == null) throw new IOException("无法读取所选文件");
                out = new FileOutputStream(tmp);
                byte[] buf = new byte[65536]; int n; long total = 0;
                while ((n = in.read(buf)) > 0) { total += n; if (total > MAX_TOTAL + 4L * 1024 * 1024) throw new IOException("ZIP 文件过大"); out.write(buf, 0, n); }
                out.close(); out = null; in.close(); in = null;
                importZipFile(tmp);
                lastImport = "imported " + tmp.length() + " bytes";
                Log.i(TAG, lastImport);
                js("window.harnessOnImported && harnessOnImported()");
            } catch (Exception e) {
                lastError = friendly(e);
                Log.e(TAG, "import failed", e);
                js("window.harnessOnImportError && harnessOnImportError(" + quote("导入失败：" + lastError) + ")");
            } finally {
                try { if (out != null) out.close(); } catch (Exception ignored) {}
                try { if (in != null) in.close(); } catch (Exception ignored) {}
                //noinspection ResultOfMethodCallIgnored
                tmp.delete();
            }
        }}).start();
    }

    private static void rmRf(File f) {
        if (f == null || !f.exists()) return;
        File[] kids = f.listFiles();
        if (kids != null) for (File k : kids) rmRf(k);
        //noinspection ResultOfMethodCallIgnored
        f.delete();
    }

    private static boolean safeRel(String p) {
        if (p == null || p.isEmpty() || p.indexOf('\\') >= 0 || p.startsWith("/") || p.indexOf('\0') >= 0) return false;
        for (String seg : p.split("/")) if (seg.isEmpty() || seg.equals(".") || seg.equals("..")) return false;
        return true;
    }

    private static String ext(String p) {
        int i = p.lastIndexOf('.');
        return i < 0 ? "" : p.substring(i).toLowerCase(Locale.ROOT);
    }

    private static boolean allowed(String p) { return DATA_EXT.contains(ext(p)); }

    /** 导入官方作者包（根有一个唯一文件夹 / character/ / 或裸 model3 文件）到私有 character 目录。 */
    private void importZipFile(File zipFile) throws IOException {
        File root = getFilesDir();
        File staging = new File(root, "character.staging");
        File live = new File(root, "character");
        rmRf(staging);
        if (!staging.mkdirs()) throw new IOException("无法创建临时目录");
        ZipFile zf = null;
        boolean ok = false;
        try {
            zf = new ZipFile(zipFile);
            List<ZipEntry> files = new ArrayList<ZipEntry>();
            for (Enumeration<? extends ZipEntry> en = zf.entries(); en.hasMoreElements(); ) {
                ZipEntry e = en.nextElement();
                if (e.isDirectory()) continue;
                String n = e.getName();
                if (n.startsWith("__MACOSX/") || n.endsWith("/.DS_Store") || n.equals(".DS_Store")) continue;
                files.add(e);
            }
            if (files.isEmpty()) throw new IOException("ZIP 为空");
            if (files.size() > MAX_FILES) throw new IOException("ZIP 条目超过 4000");
            boolean pack = false;
            for (ZipEntry e : files) {
                String n = e.getName();
                if (n.startsWith("runtime/") || n.startsWith("character/")) { pack = true; break; }
            }
            String strip = "";
            if (!pack) {
                Set<String> tops = new HashSet<String>();
                boolean allSlash = true;
                for (ZipEntry e : files) { String n = e.getName(); int k = n.indexOf('/'); if (k < 0) allSlash = false; else tops.add(n.substring(0, k)); }
                if (allSlash && tops.size() == 1) strip = tops.iterator().next() + "/";
            }
            long total = 0;
            int written = 0;
            List<String> rels = new ArrayList<String>();
            for (ZipEntry e : files) {
                String name = e.getName();
                if (name.indexOf('\\') >= 0 || name.startsWith("/") || name.indexOf('\0') >= 0) throw new IOException("不安全的路径: " + name);
                String rel;
                if (pack) {
                    if (name.startsWith("runtime/")) continue; // 复用测试器自带官方 runtime，不收包内 runtime
                    if (!name.startsWith("character/")) continue;
                    rel = name.substring("character/".length());
                    if (!safeRel(rel)) throw new IOException("不安全的路径: " + name);
                    if (!allowed(rel)) {
                        // 官方安装器对 character/ 内未知扩展名会拒收；验收器同样提示。
                        throw new IOException("character/ 内文件名扩展名不允许: " + rel + "（只允许 model3.json/moc3/贴图/动作表情等）");
                    }
                } else {
                    String nn = name;
                    if (!strip.isEmpty()) {
                        if (!nn.startsWith(strip)) throw new IOException("裸模型 ZIP 含有多个顶层目录: " + name);
                        nn = nn.substring(strip.length());
                    }
                    rel = nn;
                    if (!safeRel(rel)) throw new IOException("不安全的路径: " + name);
                    if (!allowed(rel)) continue; // PSD/工程文件跳过
                }
                if ("index.json".equals(rel) || rel.endsWith("/index.json")) continue;
                File target = new File(staging, rel);
                File parent = target.getParentFile();
                if (parent != null && !parent.exists() && !parent.mkdirs()) throw new IOException("无法创建目录");
                InputStream ein = new BufferedInputStream(zf.getInputStream(e));
                FileOutputStream fos = new FileOutputStream(target);
                try {
                    byte[] b = new byte[65536]; int n;
                    while ((n = ein.read(b)) > 0) {
                        total += n;
                        if (total > MAX_TOTAL) throw new IOException("解压后超过 400 MB");
                        fos.write(b, 0, n);
                        written += n;
                    }
                } finally { try { ein.close(); } catch (Exception ignored) {} fos.close(); }
                rels.add(rel);
            }
            if (written == 0) throw new IOException("ZIP 中没有 character/ 数据文件");
            // 确保有 model3.json
            List<String> models = new ArrayList<String>();
            for (String r : rels) if (r.toLowerCase(Locale.ROOT).endsWith(".model3.json")) models.add(r);
            if (models.isEmpty()) throw new IOException("包里没有找到 Live2D 模型（.model3.json）");
            Collections.sort(models);
            if (!new File(staging, "character.json").isFile()) {
                String m = models.get(0);
                String base = m.substring(m.lastIndexOf('/') + 1);
                base = base.substring(0, base.length() - ".model3.json".length());
                String cj = "{\"schema\":1,\"name\":" + jsonString(base) + ",\"model\":" + jsonString(m) + "}";
                FileOutputStream cf = new FileOutputStream(new File(staging, "character.json"));
                try { cf.write(cj.getBytes(StandardCharsets.UTF_8)); } finally { cf.close(); }
                rels.add("character.json");
            }
            Collections.sort(rels);
            StringBuilder idx = new StringBuilder("[");
            for (int i = 0; i < rels.size(); i++) {
                if (i > 0) idx.append(',');
                idx.append(jsonString(rels.get(i)));
            }
            idx.append(']');
            FileOutputStream iof = new FileOutputStream(new File(staging, "index.json"));
            try { iof.write(idx.toString().getBytes(StandardCharsets.UTF_8)); } finally { iof.close(); }
            Log.i(TAG, "import staged: files=" + rels.size() + " bytes=" + written + " models=" + models);
            // Replace live atomically-ish
            rmRf(live);
            if (!staging.renameTo(live)) throw new IOException("无法保存到应用目录");
            ok = true;
            lastError = "";
        } finally {
            try { if (zf != null) zf.close(); } catch (Exception ignored) {}
            if (!ok) rmRf(staging);
        }
    }

    private static String jsonString(String s) {
        StringBuilder b = new StringBuilder("\"");
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            switch (c) {
                case '\\': b.append("\\\\"); break;
                case '"': b.append("\\\""); break;
                case '\n': b.append("\\n"); break;
                case '\r': b.append("\\r"); break;
                case '\t': b.append("\\t"); break;
                default:
                    if (c < 0x20) b.append(String.format("\\u%04x", (int) c)); else b.append(c);
            }
        }
        return b.append('"').toString();
    }

    private static String mimeOf(String path) {
        String p = path.toLowerCase(Locale.ROOT);
        if (p.endsWith(".html") || p.endsWith(".htm")) return "text/html";
        if (p.endsWith(".js") || p.endsWith(".mjs")) return "application/javascript";
        if (p.endsWith(".css")) return "text/css";
        if (p.endsWith(".json")) return "application/json";
        if (p.endsWith(".png")) return "image/png";
        if (p.endsWith(".jpg") || p.endsWith(".jpeg")) return "image/jpeg";
        if (p.endsWith(".webp")) return "image/webp";
        if (p.endsWith(".svg")) return "image/svg+xml";
        if (p.endsWith(".md")) return "text/markdown";
        if (p.endsWith(".txt")) return "text/plain";
        if (p.endsWith(".wav")) return "audio/wav";
        if (p.endsWith(".mp3")) return "audio/mpeg";
        return "application/octet-stream";
    }

    private static WebResourceResponse notFound() {
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
    }

    private WebResourceResponse serve(Uri uri) {
        try {
            if (uri == null || !HOST.equals(uri.getHost())) return null;
            String path = uri.getPath();
            if (path == null) return notFound();
            if (path.contains("..") || path.indexOf('\\') >= 0) return notFound();
            InputStream in = null;
            String mime = mimeOf(path);
            if (path.startsWith("/app/")) {
                String rel = path.substring("/app/".length());
                in = getAssets().open("app/" + rel);
            } else if (path.startsWith("/pack/runtime/")) {
                String rel = path.substring("/pack/runtime/".length());
                in = getAssets().open("pack/runtime/" + rel);
            } else if (path.startsWith("/pack/character/")) {
                String rel = path.substring("/pack/character/".length());
                File f = new File(getFilesDir(), "character/" + rel);
                if (!f.isFile()) return notFound();
                in = new FileInputStream(f);
            } else if (path.equals("/") || path.equals("/app") || path.equals("/app/")) {
                return new WebResourceResponse("text/html", "utf-8", 302, "Found", new HashMap<String, String>() {{ put("Location", "/app/index.html"); }}, new ByteArrayInputStream(new byte[0]));
            } else {
                return notFound();
            }
            String enc = (mime.startsWith("text/") || mime.contains("javascript") || mime.contains("json") || mime.endsWith("xml")) ? "utf-8" : null;
            HashMap<String, String> headers = new HashMap<String, String>();
            headers.put("Cache-Control", "no-store");
            return new WebResourceResponse(mime, enc, 200, "OK", headers, in);
        } catch (Exception e) {
            // asset missing -> 404; don't leak exception into page
            return notFound();
        }
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (webView != null) { webView.onPause(); webView.pauseTimers(); }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (webView != null) { webView.resumeTimers(); webView.onResume(); }
    }

    @Override
    protected void onDestroy() {
        if (webView != null) { webView.loadUrl("about:blank"); webView.destroy(); webView = null; }
        super.onDestroy();
    }
}
