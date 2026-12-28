package com.hskhalsa.flightdelay;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.provider.CalendarContract;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;

public class MainActivity extends Activity {

    // Exposed to the page as window.AndroidBridge. Only our bundled page is loaded.
    public class Bridge {
        @JavascriptInterface
        public void shareText(String text) {
            Intent send = new Intent(Intent.ACTION_SEND);
            send.setType("text/plain");
            send.putExtra(Intent.EXTRA_TEXT, text);
            runOnUiThread(() -> startActivity(Intent.createChooser(send, "Share")));
        }

        // Sets an alarm in the phone's clock app. Clock apps only take times up to 24 hours ahead.
        @JavascriptInterface
        public void setAlarm(int hour, int minute, String message) {
            Intent i = new Intent(android.provider.AlarmClock.ACTION_SET_ALARM)
                .putExtra(android.provider.AlarmClock.EXTRA_HOUR, hour)
                .putExtra(android.provider.AlarmClock.EXTRA_MINUTES, minute)
                .putExtra(android.provider.AlarmClock.EXTRA_MESSAGE, message)
                .putExtra(android.provider.AlarmClock.EXTRA_SKIP_UI, true);
            runOnUiThread(() -> {
                try { startActivity(i); } catch (Exception e) { /* no clock app installed */ }
            });
        }

        // Opens the phone's calendar app with the event filled in. No calendar permission needed.
        @JavascriptInterface
        public void addToCalendar(String title, String beginMs, String endMs) {
            Intent i = new Intent(Intent.ACTION_INSERT).setData(CalendarContract.Events.CONTENT_URI);
            i.putExtra(CalendarContract.Events.TITLE, title);
            i.putExtra(CalendarContract.EXTRA_EVENT_BEGIN_TIME, Long.parseLong(beginMs));
            i.putExtra(CalendarContract.EXTRA_EVENT_END_TIME, Long.parseLong(endMs));
            runOnUiThread(() -> startActivity(i));
        }
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        WebView web = new WebView(this);
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true); // remembers last flight, language and history
        web.addJavascriptInterface(new Bridge(), "AndroidBridge");
        // Web links open in the phone's browser, so outside pages never get AndroidBridge.
        web.setWebViewClient(new android.webkit.WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, android.webkit.WebResourceRequest request) {
                try { startActivity(new Intent(Intent.ACTION_VIEW, request.getUrl())); } catch (Exception e) { /* no browser */ }
                return true;
            }
        });
        web.setFitsSystemWindows(true);
        web.setBackgroundColor(0xFF10233F);
        web.loadUrl("file:///android_asset/app.html");
        android.widget.FrameLayout root = new android.widget.FrameLayout(this);
        root.setFitsSystemWindows(true);
        root.setBackgroundColor(0xFF10233F);
        root.addView(web);
        setContentView(root);
    }
}
