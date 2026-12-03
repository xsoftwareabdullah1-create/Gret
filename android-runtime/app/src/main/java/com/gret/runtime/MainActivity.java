package com.gret.runtime;

import android.app.Activity;
import android.graphics.Typeface;
import android.os.Bundle;
import android.view.Gravity;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

public final class MainActivity extends Activity {
    private LinearLayout content;

    private int dp(float value) {
        return (int) (value * getResources().getDisplayMetrics().density + 0.5f);
    }

    private TextView text(String value, float size, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(size);
        view.setTextColor(0xFF202124);
        if (bold) view.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        view.setPadding(0, dp(8), 0, dp(8));
        return view;
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(0xFFF5F6F8);
        getWindow().setNavigationBarColor(0xFFF5F6F8);
        getWindow().getDecorView().setSystemUiVisibility(
            android.view.View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR |
            android.view.View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR
        );

        String title = getIntent().getStringExtra("gret_title");
        if (title == null || title.trim().isEmpty()) title = "Gret App";

        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setBackgroundColor(0xFFF5F6F8);
        page.setPadding(dp(20), dp(24), dp(20), dp(20));

        page.addView(text(title, 24, true),
            new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        page.addView(text("Gret native Android runtime", 14, false),
            new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        ScrollView scroll = new ScrollView(this);
        content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(0, dp(18), 0, dp(18));
        scroll.addView(content);
        page.addView(scroll, new LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f
        ));
        setContentView(page);

        String raw = getIntent().getStringExtra("gret_program");
        if (raw == null) raw = "[]";
        try {
            JSONArray program = new JSONArray(raw);
            for (int i = 0; i < program.length(); i++) {
                JSONObject instruction = program.getJSONObject(i);
                String type = instruction.optString("type");
                String value = instruction.optString("value");
                if ("text".equals(type)) {
                    content.addView(text(value, 17, false));
                } else if ("button".equals(type)) {
                    Button button = new Button(this);
                    button.setText(value.isEmpty() ? "Click" : value);
                    LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
                    );
                    params.topMargin = dp(12);
                    content.addView(button, params);
                    button.setOnClickListener(view -> {
                        TextView response = text("Button clicked", 16, true);
                        content.addView(response);
                        Toast.makeText(this, "Button clicked", Toast.LENGTH_SHORT).show();
                    });
                }
            }
        } catch (Exception error) {
            content.addView(text("Could not read Gret program: " + error.getMessage(), 15, true));
        }
    }
}
