package com.silentseas.game;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.view.View;
import android.view.WindowManager;
import android.content.ContentValues;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.os.Build;
import android.provider.MediaStore;
import android.util.Base64;
import android.webkit.CookieManager;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import com.silentseas.game.voice.EternalVoiceBridge;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class MainActivity extends Activity {
    private static final String ORIGIN = "https://silentseas.local";
    private static final String HOME_URL = ORIGIN + "/index.html";
    private static final String UPDATE_MANIFEST = "https://raw.githubusercontent.com/Byanka-Rail/eternal-patrol/main/update.json";
    private static final String ALLOWED_UPDATE_PREFIX = "https://raw.githubusercontent.com/Byanka-Rail/eternal-patrol/";
    private static final String BUNDLED_GAME_VERSION = BuildConfig.GAME_VERSION;   /* 앱에 담긴 게임 버전 — 빌드 때 게임 파일에서 읽는다 */
    private static final int FALLBACK_VERSION_CODE = BuildConfig.VERSION_CODE;
    /* 켤 때마다·다시 앞으로 올 때마다 확인한다. 30분 안에 거듭 켠 경우만 건너뛴다(예전 6시간). */
    private static final long UPDATE_INTERVAL_MS = 30L * 60L * 1000L;
    private static final int BACKUP_LIMIT = 64 * 1024 * 1024;   /* 한글이 많은 저장은 8MB 를 넘을 수 있다 */
    private static final int REQ_BACKUP = 401;
    private static final int REQ_RESTORE = 402;
    private static final int REQ_PICK_IMAGE = 403;   /* 옵션 — 함장 프로필 사진 */
    private ValueCallback<Uri[]> fileCallback;

    private WebView webView;
    private SharedPreferences prefs;
    private final Handler main = new Handler(Looper.getMainLooper());
    private EternalVoiceBridge voiceBridge;

    @Override protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        prefs = getSharedPreferences("eternal_patrol_native", MODE_PRIVATE);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        enterImmersive();
        cleanupStaleOverride();
        hookBack();
        createWebView(savedInstanceState);
        main.postDelayed(() -> checkForUpdates(false), 1800);
    }

    private void enterImmersive() {
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_FULLSCREEN |
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY |
                View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN |
                View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION |
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }

    private void createWebView(Bundle savedInstanceState) {
        webView = new WebView(this);
        setContentView(webView);
        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        CookieManager.getInstance().setAcceptCookie(false);
        WebView.setWebContentsDebuggingEnabled(false);

        // Optional on-device crew voice. The page still works unchanged when no voice pack is installed.
        voiceBridge = new EternalVoiceBridge(this, webView);
        webView.addJavascriptInterface(voiceBridge, "EternalVoice");
        /* 게임 화면의 「업데이트 확인」 단추가 부르는 통로 */
        webView.addJavascriptInterface(new AppBridge(), "EternalApp");
        /* <input type=file> 를 열 수 있게 — 함장 프로필 사진 고르기 */
        webView.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (fileCallback != null) fileCallback.onReceiveValue(null);
                fileCallback = callback;
                try {
                    Intent i = new Intent(Intent.ACTION_GET_CONTENT);
                    i.addCategory(Intent.CATEGORY_OPENABLE);
                    i.setType("image/*");
                    startActivityForResult(Intent.createChooser(i, "사진 고르기"), REQ_PICK_IMAGE);
                    return true;
                } catch (ActivityNotFoundException e) {
                    fileCallback = null;
                    Toast.makeText(MainActivity.this, "사진을 고를 앱이 없습니다.", Toast.LENGTH_SHORT).show();
                    return false;
                }
            }
        });

        webView.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                Uri u = request.getUrl();
                if ("https".equalsIgnoreCase(u.getScheme()) && "silentseas.local".equalsIgnoreCase(u.getHost())) {
                    String path = u.getPath();
                    if (path == null || "/".equals(path) || "/index.html".equals(path)) {
                        try {
                            return new WebResourceResponse("text/html", "utf-8", new ByteArrayInputStream(gameHtmlBytes()));
                        } catch (Exception e) {
                            return textResponse("게임 파일을 읽지 못했습니다: " + e.getMessage());
                        }
                    }
                    return textResponse("");
                }
                return textResponse("");
            }

            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri u = request.getUrl();
                if (u != null && "mailto".equalsIgnoreCase(u.getScheme())) {
                    try { startActivity(new Intent(Intent.ACTION_SENDTO, u)); }
                    catch (ActivityNotFoundException ignored) { Toast.makeText(MainActivity.this, "메일 앱을 찾을 수 없습니다.", Toast.LENGTH_SHORT).show(); }
                    return true;
                }
                return !(u != null && "silentseas.local".equalsIgnoreCase(u.getHost()));
            }

            @Override public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                if (voiceBridge != null) voiceBridge.onPageReady();
            }
        });

        if (savedInstanceState == null || webView.restoreState(savedInstanceState) == null) {
            webView.loadUrl(HOME_URL);
        }
    }

    private WebResourceResponse textResponse(String text) {
        return new WebResourceResponse("text/plain", "utf-8", new ByteArrayInputStream(text.getBytes(StandardCharsets.UTF_8)));
    }

    private byte[] gameHtmlBytes() throws Exception {
        File f = overrideFile();
        String ov = prefs.getString("overrideGameVersion", "");
        if (f.isFile() && compareVersion(ov, BUNDLED_GAME_VERSION) > 0) {
            return readAll(new FileInputStream(f), 64 * 1024 * 1024);
        }
        return readAll(getAssets().open("index.html"), 64 * 1024 * 1024);
    }

    private File overrideFile() { return new File(getFilesDir(), "game_override.html"); }

    private void cleanupStaleOverride() {
        String ov = prefs.getString("overrideGameVersion", "");
        if (compareVersion(ov, BUNDLED_GAME_VERSION) <= 0) {
            File f = overrideFile();
            if (f.exists()) f.delete();
            prefs.edit().remove("overrideGameVersion").apply();
        }
    }

    private String currentGameVersion() {
        String ov = prefs.getString("overrideGameVersion", "");
        return compareVersion(ov, BUNDLED_GAME_VERSION) > 0 ? ov : BUNDLED_GAME_VERSION;
    }

    private int compareVersion(String a, String b) {
        String[] aa = (a == null ? "" : a).split("[^0-9]+");
        String[] bb = (b == null ? "" : b).split("[^0-9]+");
        int n = Math.max(aa.length, bb.length);
        for (int i = 0; i < n; i++) {
            int x = i < aa.length && !aa[i].isEmpty() ? safeInt(aa[i]) : 0;
            int y = i < bb.length && !bb[i].isEmpty() ? safeInt(bb[i]) : 0;
            if (x != y) return Integer.compare(x, y);
        }
        return 0;
    }

    private int safeInt(String x) { try { return Integer.parseInt(x); } catch (Exception e) { return 0; } }

    private void checkForUpdates(boolean userInitiated) {
        long now = System.currentTimeMillis();
        if (!userInitiated && now - prefs.getLong("lastUpdateCheck", 0L) < UPDATE_INTERVAL_MS) return;
        prefs.edit().putLong("lastUpdateCheck", now).apply();
        new Thread(() -> {
            try {
                String manifestText = new String(download(UPDATE_MANIFEST, 512 * 1024), StandardCharsets.UTF_8);
                JSONObject m = new JSONObject(manifestText);
                String remote = m.optString("gameVersion", "").trim();
                String url = m.optString("url", m.optString("htmlUrl", "")).trim();
                String sha = m.optString("sha256", "").trim().toLowerCase(Locale.ROOT);
                if (compareVersion(remote, currentGameVersion()) <= 0) {
                    if (userInitiated) main.post(() -> Toast.makeText(this, "현재 게임이 최신입니다.", Toast.LENGTH_SHORT).show());
                    return;
                }
                if (!allowedUpdateUrl(url)) throw new IllegalStateException("허용되지 않은 업데이트 주소");
                main.post(() -> new AlertDialog.Builder(this)
                        .setTitle("ETERNAL PATROL 업데이트")
                        .setMessage("게임 데이터 " + remote + " 버전이 있습니다. 내려받을까요?")
                        .setNegativeButton("나중에", null)
                        .setPositiveButton("업데이트", (d, w) -> installHtmlUpdate(remote, url, sha))
                        .show());
            } catch (Exception e) {
                if (userInitiated) main.post(() -> Toast.makeText(this, "업데이트 확인 실패", Toast.LENGTH_SHORT).show());
            }
        }, "EP-update-check").start();
    }

    private boolean allowedUpdateUrl(String url) {
        return url != null && url.startsWith(ALLOWED_UPDATE_PREFIX) && url.startsWith("https://");
    }

    private void installHtmlUpdate(String version, String url, String sha256) {
        Toast.makeText(this, "업데이트를 내려받는 중입니다.", Toast.LENGTH_SHORT).show();
        new Thread(() -> {
            try {
                byte[] data = download(url, 64 * 1024 * 1024);   // v6.93.2 — 16MB 를 넘으면 실패하던 한도를 넉넉히
                String head = new String(data, 0, Math.min(data.length, 4096), StandardCharsets.UTF_8).toLowerCase(Locale.ROOT);
                if (!head.contains("<html") || !head.contains("<script")) throw new IllegalStateException("HTML 검증 실패");
                if (!sha256.isEmpty() && !sha256.equals(hexSha256(data))) throw new IllegalStateException("SHA-256 불일치");
                File tmp = new File(getFilesDir(), "game_override.tmp");
                try (FileOutputStream fos = new FileOutputStream(tmp)) { fos.write(data); }
                File dst = overrideFile();
                if (dst.exists() && !dst.delete()) throw new IllegalStateException("기존 업데이트 삭제 실패");
                if (!tmp.renameTo(dst)) throw new IllegalStateException("업데이트 설치 실패");
                prefs.edit().putString("overrideGameVersion", version).apply();
                main.post(() -> {
                    Toast.makeText(this, "업데이트 완료 · " + version, Toast.LENGTH_SHORT).show();
                    webView.loadUrl(HOME_URL);
                });
            } catch (Exception e) {
                final String why = e.getMessage() != null ? e.getMessage() : e.getClass().getSimpleName();
                main.post(() -> Toast.makeText(this, "업데이트 설치 실패 — " + why, Toast.LENGTH_LONG).show());
            }
        }, "EP-update-install").start();
    }

    private byte[] download(String url, int limit) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(8000);
        c.setReadTimeout(15000);
        c.setInstanceFollowRedirects(true);
        c.setRequestProperty("User-Agent", "ETERNAL-PATROL-Android/6.25.5");
        int code = c.getResponseCode();
        if (code < 200 || code >= 300) throw new IllegalStateException("HTTP " + code);
        try (InputStream in = c.getInputStream()) { return readAll(in, limit); }
        finally { c.disconnect(); }
    }

    private byte[] readAll(InputStream in, int limit) throws Exception {
        try (InputStream src = in; ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            byte[] buf = new byte[8192]; int n, total = 0;
            while ((n = src.read(buf)) >= 0) {
                total += n; if (total > limit) throw new IllegalStateException("파일이 너무 큽니다.");
                out.write(buf, 0, n);
            }
            return out.toByteArray();
        }
    }

    private String hexSha256(byte[] data) throws Exception {
        byte[] d = MessageDigest.getInstance("SHA-256").digest(data);
        StringBuilder sb = new StringBuilder();
        for (byte b : d) sb.append(String.format(Locale.ROOT, "%02x", b));
        return sb.toString();
    }

    private int installedAndroidVersionCode() {
        try {
            android.content.pm.PackageInfo p = getPackageManager().getPackageInfo(getPackageName(), 0);
            if (android.os.Build.VERSION.SDK_INT >= 28) return (int) Math.min(Integer.MAX_VALUE, p.getLongVersionCode());
            return p.versionCode;
        } catch (Exception e) { return FALLBACK_VERSION_CODE; }
    }

    private void saveGameNow() {
        if (webView == null) return;
        webView.evaluateJavascript("try{if(window.Campaign&&Campaign.save)Campaign.save();if(window.War&&War.save)War.save();var f=document.getElementById('epFleetGame'),w=f&&f.contentWindow;if(w&&w.LD&&w.LD.saveOps)w.LD.saveOps();}catch(e){}", null);
    }

    private void requestBackup() {
        saveGameNow();
        String js = "(function(){try{var b={format:'ETERNAL_PATROL_ANDROID_BACKUP',schema:2,gameVersion:'" + BUNDLED_GAME_VERSION + "',createdAt:new Date().toISOString(),localStorage:{}};for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);b.localStorage[k]=localStorage.getItem(k);}return JSON.stringify(b);}catch(e){return JSON.stringify({error:String(e)});}})()";
        webView.evaluateJavascript(js, value -> {
            try {
                String decoded = decodeJsString(value);
                JSONObject check = new JSONObject(decoded);
                if (check.has("error")) throw new IllegalStateException(check.optString("error"));
                /* 파일 고르개가 떠 있는 동안 앱이 메모리에서 내려가도 백업이 비지 않게 파일로 둔다 */
                try (FileOutputStream fos = new FileOutputStream(backupTemp())) { fos.write(decoded.getBytes(StandardCharsets.UTF_8)); }
                Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("application/json");
                String stamp = new SimpleDateFormat("yyyyMMdd_HHmm", Locale.ROOT).format(new Date());
                i.putExtra(Intent.EXTRA_TITLE, "ETERNAL_PATROL_BACKUP_" + stamp + ".json");
                startActivityForResult(i, REQ_BACKUP);
            } catch (Exception e) { Toast.makeText(this, "백업 준비 실패", Toast.LENGTH_LONG).show(); }
        });
    }

    private File backupTemp() { return new File(getCacheDir(), "backup.tmp.json"); }

    /** 백업 파일이면 그대로, 옛 앱이 사진첩에 저장한 그림(PNG)이면 epSv 칸의 글을 돌려준다. */
    private static String backupText(byte[] b) {
        java.nio.ByteBuffer v = java.nio.ByteBuffer.wrap(b);
        if (b.length < 8 || v.getInt(0) != 0x89504E47) return new String(b, StandardCharsets.UTF_8);
        for (int p = 8; p + 12 <= b.length; ) {
            int n = v.getInt(p);
            if (n < 0 || n > b.length - p - 12) break;
            if (v.getInt(p + 4) == 0x65705376) return new String(b, p + 8, n, StandardCharsets.UTF_8);
            p += 12 + n;
        }
        return "";
    }

    private String decodeJsString(String value) throws Exception {
        if (value == null || "null".equals(value)) throw new IllegalStateException("빈 결과");
        return new JSONArray("[" + value + "]").getString(0);
    }

    private void requestRestore() {
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("*/*");   /* .json 을 다른 형식으로 알리는 파일 앱에서도 고를 수 있게 */
        startActivityForResult(i, REQ_RESTORE);
    }

    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_PICK_IMAGE) {
            if (fileCallback != null) {
                fileCallback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(resultCode, data));
                fileCallback = null;
            }
            return;
        }
        if (resultCode != RESULT_OK || data == null || data.getData() == null) return;
        Uri uri = data.getData();
        if (requestCode == REQ_BACKUP) {
            try (OutputStream out = getContentResolver().openOutputStream(uri)) {
                if (out == null) throw new IllegalStateException("출력 스트림 없음");
                out.write(readAll(new FileInputStream(backupTemp()), BACKUP_LIMIT));
                out.flush();
                backupTemp().delete();
                Toast.makeText(this, "세이브 백업 완료", Toast.LENGTH_SHORT).show();
            } catch (Exception e) { Toast.makeText(this, "백업 저장 실패", Toast.LENGTH_LONG).show(); }
        } else if (requestCode == REQ_RESTORE) {
            try (InputStream in = getContentResolver().openInputStream(uri)) {
                if (in == null) throw new IllegalStateException("입력 스트림 없음");
                String json = backupText(readAll(in, BACKUP_LIMIT));
                JSONObject root = new JSONObject(json);
                JSONObject ls = root.optJSONObject("localStorage");
                if (ls == null) throw new IllegalStateException("localStorage 없음");
                new AlertDialog.Builder(this)
                        .setTitle("세이브 복원")
                        .setMessage("현재 앱 저장을 백업 파일의 내용으로 교체합니다.")
                        .setNegativeButton("취소", null)
                        .setPositiveButton("복원", (d, w) -> applyRestore(json))
                        .show();
            } catch (Exception e) { Toast.makeText(this, "백업 파일을 읽을 수 없습니다.", Toast.LENGTH_LONG).show(); }
        }
    }

    /* 불러온 뒤 화면이 닫힐 때 게임이 옛 상태를 자동 저장해 덮지 않도록, 다시 불러올 때까지 저장을 막는다. */
    private void applyRestore(String json) {
        String quoted = JSONObject.quote(json);
        String js = "(function(){try{var b=JSON.parse(" + quoted + ");var d=b.localStorage||{};var f=document.getElementById('epFleetGame');if(f)f.remove();localStorage.clear();Object.keys(d).forEach(function(k){if(typeof d[k]==='string')localStorage.setItem(k,d[k]);});Storage.prototype.setItem=Storage.prototype.removeItem=Storage.prototype.clear=function(){};return 'OK';}catch(e){return 'ERR:'+e;}})()";
        webView.evaluateJavascript(js, value -> {
            if (value != null && value.contains("OK")) {
                Toast.makeText(this, "세이브 복원 완료", Toast.LENGTH_SHORT).show();
                webView.loadUrl(HOME_URL);
            } else Toast.makeText(this, "세이브 복원 실패", Toast.LENGTH_LONG).show();
        });
    }

    private void showAppMenu() {
        final String[] items = {"게임 계속", "세이브 백업", "세이브 복원", "업데이트 확인", "게임 새로고침", "앱 종료"};
        new AlertDialog.Builder(this).setTitle("ETERNAL PATROL")
                .setItems(items, (d, which) -> {
                    if (which == 1) requestBackup();
                    else if (which == 2) requestRestore();
                    else if (which == 3) checkForUpdates(true);
                    else if (which == 4) webView.loadUrl(HOME_URL);
                    else if (which == 5) finish();
                }).show();
    }

    /* 안드로이드 16 에서는 targetSdk 36 앱의 onBackPressed 가 불리지 않고 앱이 꺼진다. 새 통로에도 같은 일을 건다. */
    private void hookBack() {
        if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::onBackPressed);
    }

    /** v6.91.0 — 게임 위에 결과 이미지·3D 복기 같은 창이 떠 있으면 그것부터 닫는다. 없을 때만 앱 메뉴. */
    @Override public void onBackPressed() {
        if (webView == null) { showAppMenu(); return; }
        try {
            webView.evaluateJavascript("(function(){try{return !!(window.EP_onBack&&window.EP_onBack());}catch(e){return false;}})()",
                    v -> { if (!"true".equals(v)) showAppMenu(); });
        } catch (Throwable t) { showAppMenu(); }
    }

    /** 게임(HTML)에서 부르는 앱 기능 — 업데이트 확인과 버전 조회만 연다. */
    public class AppBridge {
        @android.webkit.JavascriptInterface public void checkUpdate() { main.post(() -> checkForUpdates(true)); }
        /* 새 앱인지도 이 함수가 있는지로 가린다(게임의 ep-v7410-app-script) */
        @android.webkit.JavascriptInterface public void restoreSaves() { main.post(MainActivity.this::requestRestore); }
        @android.webkit.JavascriptInterface public String gameVersion() { return currentGameVersion(); }
        /* 결과 한 장 이미지 — 사진첩(Pictures/EternalPatrol)에 넣고 공유 창을 연다 */
        @android.webkit.JavascriptInterface public boolean shareImage(String base64Png, String name) {
            try {
                byte[] png = Base64.decode(base64Png, Base64.DEFAULT);
                String file = (name == null || name.isEmpty()) ? ("ETERNAL_PATROL_" + System.currentTimeMillis() + ".png") : name.replaceAll("[^A-Za-z0-9_.-]", "_");
                Uri uri;
                if (Build.VERSION.SDK_INT >= 29) {
                    ContentValues v = new ContentValues();
                    v.put(MediaStore.Images.Media.DISPLAY_NAME, file);
                    v.put(MediaStore.Images.Media.MIME_TYPE, "image/png");
                    v.put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/EternalPatrol");
                    v.put(MediaStore.Images.Media.IS_PENDING, 1);
                    uri = getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
                    if (uri == null) throw new IllegalStateException("insert failed");
                    try (OutputStream out = getContentResolver().openOutputStream(uri)) {
                        if (out == null) throw new IllegalStateException("no stream");
                        out.write(png);
                    }
                    v.clear(); v.put(MediaStore.Images.Media.IS_PENDING, 0);
                    getContentResolver().update(uri, v, null, null);
                } else {
                    Bitmap bmp = BitmapFactory.decodeByteArray(png, 0, png.length);
                    String u = MediaStore.Images.Media.insertImage(getContentResolver(), bmp, file, "ETERNAL PATROL");
                    if (u == null) throw new IllegalStateException("insert failed");
                    uri = Uri.parse(u);
                }
                final Uri shared = uri;
                main.post(() -> {
                    Toast.makeText(MainActivity.this, "사진첩에 저장했습니다 (Pictures/EternalPatrol)", Toast.LENGTH_SHORT).show();
                    Intent send = new Intent(Intent.ACTION_SEND);
                    send.setType("image/png");
                    send.putExtra(Intent.EXTRA_STREAM, shared);
                    send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    try { startActivity(Intent.createChooser(send, "결과 이미지 공유")); } catch (ActivityNotFoundException ignored) {}
                });
                return true;
            } catch (Exception e) {
                main.post(() -> Toast.makeText(MainActivity.this, "이미지를 저장하지 못했습니다.", Toast.LENGTH_LONG).show());
                return false;
            }
        }
    }

    @Override protected void onPause() {
        saveGameNow();
        if (voiceBridge != null) voiceBridge.stop();
        if (webView != null) { webView.onPause(); webView.pauseTimers(); }
        super.onPause();
    }

    @Override protected void onResume() {
        super.onResume();
        enterImmersive();
        if (webView != null) { webView.onResume(); webView.resumeTimers(); }
        main.postDelayed(() -> checkForUpdates(false), 1500);   /* 다시 앞으로 올 때도 확인(30분 간격) */
    }

    @Override protected void onSaveInstanceState(Bundle outState) {
        if (webView != null) webView.saveState(outState);
        super.onSaveInstanceState(outState);
    }

    @Override protected void onDestroy() {
        if (voiceBridge != null) { voiceBridge.close(); voiceBridge = null; }
        if (webView != null) { webView.stopLoading(); webView.destroy(); }
        super.onDestroy();
    }
}
