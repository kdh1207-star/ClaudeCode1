package com.kdh1207.cleaner;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.ContentUris;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.GradientDrawable;
import android.media.MediaScannerConnection;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.Environment;
import android.provider.MediaStore;
import android.provider.Settings;
import android.text.TextUtils;
import android.util.TypedValue;
import android.text.InputType;
import android.view.Gravity;
import android.view.HapticFeedbackConstants;
import android.view.MotionEvent;
import android.view.VelocityTracker;
import android.view.View;
import android.view.ViewConfiguration;
import android.view.ViewGroup;
import android.webkit.MimeTypeMap;
import android.widget.BaseAdapter;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.io.File;
import java.text.NumberFormat;
import java.text.SimpleDateFormat;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.Date;
import java.util.EnumSet;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * 오래된 파일부터 한 장씩 카드로 보여준다.
 * 오른쪽으로 넘기면 남기기, 왼쪽으로 넘기면 삭제함으로. 삭제함에서 골라 한 번에 지운다.
 */
public class MainActivity extends Activity {
    private static final int BG = Color.rgb(244, 244, 241);
    private static final int TEXT1 = Color.rgb(28, 28, 26);
    private static final int TEXT2 = Color.rgb(100, 99, 95);
    private static final int LINE = Color.rgb(222, 221, 216);
    private static final int ACCENT = Color.rgb(42, 120, 214);
    private static final int KEEP = Color.rgb(28, 150, 90);
    private static final int DELETE = Color.rgb(222, 64, 64);
    private static final int REQ_STORAGE = 1;
    private static final Comparator<FileItem> OLDEST_FIRST = (a, b) -> {
        int c = Long.compare(a.modified, b.modified);
        return c != 0 ? c : a.path.compareTo(b.path);
    };

    private Store store;
    private Thumbs thumbs;

    // 고르기
    private List<FileItem> allFiles;       // 검색한 전체 파일 (오래된 순)
    private List<FileItem> queue;          // 오래된 순, 아직 안 고른 파일 (pos 앞은 이미 고름)
    private int pos;
    private final ArrayDeque<Decision> history = new ArrayDeque<>();
    private boolean scanning;
    private boolean animating;
    private boolean fast;                  // 버튼을 꾹 눌러 연속으로 넘기는 중
    private TextView scanText;
    private FrameLayout cardArea;
    private Card topCard;
    private Card nextCard;
    private TextView remainText;

    // 삭제함
    private final Set<String> selected = new HashSet<>();
    private List<FileItem> trashItems = new ArrayList<>();

    private boolean trashScreen;
    private TextView tabPick;
    private TextView tabTrash;
    private FrameLayout content;

    private static final class Decision {
        final FileItem item;
        final boolean keep;

        Decision(FileItem item, boolean keep) {
            this.item = item;
            this.keep = keep;
        }
    }

    /** 카드 한 장 */
    private static final class Card extends FrameLayout {
        FileItem item;
        ImageView image;
        TextView keepStamp;
        TextView deleteStamp;

        Card(Activity a) {
            super(a);
        }
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        store = new Store(this);
        thumbs = new Thumbs();
        getWindow().setStatusBarColor(BG);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (!hasPermission()) {
            showPermission();
            return;
        }
        if (content == null) buildShell();
        if (queue == null && !scanning) startScan();
        else render();
    }

    @Override
    public void onBackPressed() {
        if (trashScreen) {
            trashScreen = false;
            render();
        } else {
            super.onBackPressed();
        }
    }

    // ---------- 권한 ----------
    private boolean hasPermission() {
        if (Build.VERSION.SDK_INT >= 30) return Environment.isExternalStorageManager();
        return checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) == PackageManager.PERMISSION_GRANTED;
    }

    private void askPermission() {
        if (Build.VERSION.SDK_INT >= 30) {
            try {
                startActivity(new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                        Uri.parse("package:" + getPackageName())));
            } catch (ActivityNotFoundException e) {
                startActivity(new Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION));
            }
        } else {
            requestPermissions(new String[]{Manifest.permission.READ_EXTERNAL_STORAGE,
                    Manifest.permission.WRITE_EXTERNAL_STORAGE}, REQ_STORAGE);
        }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] results) {
        super.onRequestPermissionsResult(requestCode, permissions, results);
        // 권한 창이 닫히면 onResume 에서 이어서 진행한다
    }

    private void showPermission() {
        content = null;
        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(BG);
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(24), dp(48), dp(24), dp(32));
        scroll.addView(box);

        TextView t = text("파일 정리", 26, TEXT1);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        box.addView(t);
        box.addView(space(12));
        box.addView(text("휴대폰 속 파일을 오래된 것부터 한 장씩 보여 드려요.\n\n"
                + "👉 오른쪽으로 넘기면 남기기\n👈 왼쪽으로 넘기면 삭제함으로\n\n"
                + "삭제함에서 지울 파일을 골라(모두 선택 가능) 한 번에 지워요. 삭제함에 넣기만 해서는 아무것도 지워지지 않아요.", 16, TEXT2));
        box.addView(space(24));
        box.addView(text(Build.VERSION.SDK_INT >= 30
                ? "사진뿐 아니라 다운로드·문서 파일까지 보려면 '모든 파일 접근' 권한이 필요해요. 다음 화면에서 '파일 정리'를 켜고 돌아오세요."
                : "저장공간 접근을 허용해 주세요.", 14, TEXT2));
        box.addView(space(16));
        Button b = bigButton("권한 허용하러 가기", ACCENT);
        b.setOnClickListener(v -> askPermission());
        box.addView(b);
        setContentView(scroll);
    }

    // ---------- 화면 틀 ----------
    private void buildShell() {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(BG);

        LinearLayout header = new LinearLayout(this);
        header.setGravity(Gravity.CENTER_VERTICAL);
        header.setPadding(dp(20), dp(14), dp(8), dp(6));
        TextView title = text("파일 정리", 22, TEXT1);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        header.addView(title, new LinearLayout.LayoutParams(0, -2, 1));
        TextView gear = text("⚙", 24, TEXT2);
        gear.setPadding(dp(14), dp(6), dp(14), dp(6));
        gear.setOnClickListener(v -> showSettings());
        header.addView(gear);
        root.addView(header);

        LinearLayout tabs = new LinearLayout(this);
        tabs.setPadding(dp(16), dp(4), dp(16), dp(8));
        tabPick = tab("고르기");
        tabPick.setOnClickListener(v -> {
            trashScreen = false;
            render();
        });
        tabTrash = tab("삭제함");
        tabTrash.setOnClickListener(v -> {
            trashScreen = true;
            render();
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, dp(44), 1);
        tabs.addView(tabPick, lp);
        LinearLayout.LayoutParams lp2 = new LinearLayout.LayoutParams(0, dp(44), 1);
        lp2.leftMargin = dp(8);
        tabs.addView(tabTrash, lp2);
        root.addView(tabs);

        content = new FrameLayout(this);
        content.setClipChildren(false);
        root.addView(content, new LinearLayout.LayoutParams(-1, 0, 1));
        setContentView(root);
    }

    private TextView tab(String label) {
        TextView t = text(label, 15, TEXT1);
        t.setGravity(Gravity.CENTER);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        return t;
    }

    private void styleTab(TextView t, boolean on) {
        t.setBackground(round(on ? TEXT1 : Color.WHITE, 22, on ? 0 : LINE));
        t.setTextColor(on ? Color.WHITE : TEXT1);
    }

    private void render() {
        if (content == null) return;
        styleTab(tabPick, !trashScreen);
        styleTab(tabTrash, trashScreen);
        int n = store.trashCount();
        tabTrash.setText(n > 0 ? "삭제함 " + fmtCount(n) : "삭제함");
        content.removeAllViews();
        if (trashScreen) renderTrash();
        else renderPick();
    }

    // ---------- 검색 ----------
    private List<File> roots() {
        List<File> roots = new ArrayList<>();
        roots.add(Environment.getExternalStorageDirectory());
        // SD 카드
        File[] dirs = getExternalFilesDirs(null);
        for (int i = 1; dirs != null && i < dirs.length; i++) {
            if (dirs[i] == null) continue;
            String p = dirs[i].getAbsolutePath();
            int cut = p.indexOf("/Android/data");
            if (cut > 0) roots.add(new File(p.substring(0, cut)));
        }
        return roots;
    }

    private void startScan() {
        scanning = true;
        queue = null;
        pos = 0;
        history.clear();
        render();
        boolean hidden = store.showHidden();
        List<File> roots = roots();
        new Thread(() -> {
            List<FileItem> all = Scanner.scan(roots, hidden, count -> runOnUiThread(() -> {
                if (scanText != null) scanText.setText("파일 찾는 중… " + fmtCount(count) + "개");
            }));
            Collections.sort(all, OLDEST_FIRST);
            runOnUiThread(() -> {
                allFiles = all;
                scanning = false;
                applyFilter();
            });
        }).start();
    }

    /** 종류·크기 조건에 맞고 아직 안 고른 파일로 고르기 목록을 다시 만든다 (다시 검색하지 않음). */
    private void applyFilter() {
        if (allFiles == null) return;
        // 고른 기록은 화면 쪽에서 바뀌므로 화면 스레드에서 거른다
        Set<FileItem.Type> types = store.types();
        long minSize = store.minSize();
        List<FileItem> list = new ArrayList<>();
        for (FileItem f : allFiles) {
            if (!types.contains(f.type)) continue;
            if (f.size < minSize) continue;
            if (store.isKept(f) || store.inTrash(f.path)) continue;
            list.add(f);
        }
        queue = list;
        pos = 0;
        history.clear();
        render();
    }

    // ---------- 고르기 화면 ----------
    private void renderPick() {
        topCard = null;
        nextCard = null;
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setClipChildren(false);
        content.addView(box, new FrameLayout.LayoutParams(-1, -1));

        if (scanning || queue == null) {
            LinearLayout c = new LinearLayout(this);
            c.setOrientation(LinearLayout.VERTICAL);
            c.setGravity(Gravity.CENTER);
            c.addView(new ProgressBar(this));
            scanText = text("파일 찾는 중…", 15, TEXT2);
            scanText.setGravity(Gravity.CENTER);
            scanText.setPadding(0, dp(12), 0, 0);
            c.addView(scanText);
            box.addView(c, new LinearLayout.LayoutParams(-1, -1));
            return;
        }
        scanText = null;

        LinearLayout chips = new LinearLayout(this);
        chips.setPadding(dp(16), 0, dp(16), dp(8));
        boolean images = store.types().contains(FileItem.Type.IMAGE);
        TextView imgChip = chip(images ? "🖼 사진 포함" : "🖼 사진 건너뜀", !images);
        imgChip.setOnClickListener(v -> {
            Set<FileItem.Type> t = store.types();
            if (!t.remove(FileItem.Type.IMAGE)) t.add(FileItem.Type.IMAGE);
            store.setTypes(t);
            toast(t.contains(FileItem.Type.IMAGE) ? "사진도 보여 줘요." : "사진은 건너뛰어요.");
            applyFilter();
        });
        chips.addView(imgChip);
        long min = store.minSize();
        TextView sizeChip = chip(min > 0 ? "📏 " + fmtSize(min) + " 이상만" : "📏 크기 전체", min > 0);
        sizeChip.setOnClickListener(v -> pickMinSize());
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(-2, -2);
        clp.leftMargin = dp(8);
        chips.addView(sizeChip, clp);
        box.addView(chips);

        remainText = text("", 13, TEXT2);
        remainText.setPadding(dp(20), 0, dp(20), dp(8));
        box.addView(remainText);

        cardArea = new FrameLayout(this);
        cardArea.setClipChildren(false);
        cardArea.setPadding(dp(16), dp(4), dp(16), dp(8));
        box.addView(cardArea, new LinearLayout.LayoutParams(-1, 0, 1));

        LinearLayout buttons = new LinearLayout(this);
        buttons.setGravity(Gravity.CENTER);
        buttons.setPadding(dp(16), dp(8), dp(16), dp(20));
        Button undo = circleButton("↶", TEXT2, 52);
        repeatOnHold(undo, this::undo);
        Button del = circleButton("✕", DELETE, 68);
        repeatOnHold(del, () -> decide(false));
        Button keep = circleButton("✓", KEEP, 68);
        repeatOnHold(keep, () -> decide(true));
        buttons.addView(labeled(del, "삭제함으로"));
        buttons.addView(labeled(undo, "되돌리기"));
        buttons.addView(labeled(keep, "남기기"));
        box.addView(buttons);

        renderCards();
    }

    private View labeled(Button b, String label) {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setGravity(Gravity.CENTER_HORIZONTAL);
        l.addView(b);
        TextView t = text(label, 12, TEXT2);
        t.setPadding(0, dp(4), 0, 0);
        l.addView(t);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(dp(96), -2);
        l.setLayoutParams(lp);
        return l;
    }

    private void renderCards() {
        if (cardArea == null) return;
        cardArea.removeAllViews();
        topCard = null;
        nextCard = null;
        int left = queue.size() - pos;
        remainText.setText(left > 0
                ? "오래된 파일부터 · 남은 파일 " + fmtCount(left) + "개 · 카드를 누르면 열어 볼 수 있어요"
                : "");
        if (left <= 0) {
            LinearLayout empty = new LinearLayout(this);
            empty.setOrientation(LinearLayout.VERTICAL);
            empty.setGravity(Gravity.CENTER);
            TextView big = text(queue.isEmpty() ? "📭" : "🎉", 56, TEXT1);
            big.setGravity(Gravity.CENTER);
            empty.addView(big);
            int n = store.trashCount();
            TextView msg = text(queue.isEmpty()
                    ? "고를 파일이 없어요.\n설정(⚙)에서 파일 종류를 바꾸거나 다시 검색해 보세요."
                    : "다 봤어요!" + (n > 0 ? "\n삭제함에 " + fmtCount(n) + "개가 모여 있어요." : ""), 16, TEXT2);
            msg.setGravity(Gravity.CENTER);
            msg.setPadding(0, dp(12), 0, dp(16));
            empty.addView(msg);
            if (n > 0) {
                Button go = bigButton("삭제함 열기", DELETE);
                go.setOnClickListener(v -> {
                    trashScreen = true;
                    render();
                });
                empty.addView(go, new LinearLayout.LayoutParams(dp(200), -2));
            }
            cardArea.addView(empty, new FrameLayout.LayoutParams(-1, -1));
            return;
        }
        if (pos + 1 < queue.size()) {
            nextCard = makeCard(queue.get(pos + 1));
            nextCard.setScaleX(0.94f);
            nextCard.setScaleY(0.94f);
            cardArea.addView(nextCard, new FrameLayout.LayoutParams(-1, -1));
        }
        topCard = makeCard(queue.get(pos));
        cardArea.addView(topCard, new FrameLayout.LayoutParams(-1, -1));
        attachSwipe(topCard);
        // 그 다음 카드 그림도 미리 만들어 둔다
        if (pos + 2 < queue.size()) thumbs.load(queue.get(pos + 2), cardPx(), b -> { });
    }

    private int cardPx() {
        return Math.min(1080, getResources().getDisplayMetrics().widthPixels);
    }

    private Card makeCard(FileItem f) {
        Card card = new Card(this);
        card.item = f;
        card.setBackground(round(Color.WHITE, 20, 0));
        card.setElevation(dp(4));
        card.setClipToOutline(true);

        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        card.addView(col, new FrameLayout.LayoutParams(-1, -1));

        FrameLayout preview = new FrameLayout(this);
        preview.setBackgroundColor(Color.rgb(236, 235, 231));
        TextView ph = text(f.type.icon + "\n" + (f.ext.isEmpty() ? "파일" : f.ext.toUpperCase(Locale.ROOT)), 18, TEXT2);
        ph.setGravity(Gravity.CENTER);
        ph.setTypeface(Typeface.DEFAULT_BOLD);
        ph.setLineSpacing(0, 1.2f);
        preview.addView(ph, new FrameLayout.LayoutParams(-1, -1));
        ImageView img = new ImageView(this);
        img.setScaleType(ImageView.ScaleType.FIT_CENTER);
        preview.addView(img, new FrameLayout.LayoutParams(-1, -1));
        if (f.type == FileItem.Type.VIDEO) {
            TextView play = text("▶", 40, Color.WHITE);
            play.setGravity(Gravity.CENTER);
            play.setShadowLayer(dp(6), 0, 0, Color.argb(160, 0, 0, 0));
            preview.addView(play, new FrameLayout.LayoutParams(-1, -1));
        }
        col.addView(preview, new LinearLayout.LayoutParams(-1, 0, 1));
        card.image = img;
        thumbs.load(f, cardPx(), b -> {
            if (b != null) {
                img.setImageBitmap(b);
                ph.setVisibility(View.GONE);
            }
        });

        LinearLayout info = new LinearLayout(this);
        info.setOrientation(LinearLayout.VERTICAL);
        info.setPadding(dp(18), dp(14), dp(18), dp(16));
        TextView name = text(f.name, 17, TEXT1);
        name.setTypeface(Typeface.DEFAULT_BOLD);
        name.setMaxLines(2);
        name.setEllipsize(TextUtils.TruncateAt.END);
        info.addView(name);
        TextView date = text(fmtDate(f.modified) + " · " + fmtAgo(f.modified), 14, TEXT1);
        date.setPadding(0, dp(4), 0, 0);
        info.addView(date);
        TextView meta = text(fmtSize(f.size) + " · " + f.type.label + "\n" + shortFolder(f.folder()), 13, TEXT2);
        meta.setPadding(0, dp(2), 0, 0);
        meta.setMaxLines(2);
        meta.setEllipsize(TextUtils.TruncateAt.END);
        info.addView(meta);
        col.addView(info);

        card.keepStamp = stamp("남기기", KEEP, -14);
        FrameLayout.LayoutParams kl = new FrameLayout.LayoutParams(-2, -2, Gravity.TOP | Gravity.START);
        kl.setMargins(dp(20), dp(28), 0, 0);
        card.addView(card.keepStamp, kl);
        card.deleteStamp = stamp("삭제", DELETE, 14);
        FrameLayout.LayoutParams dl = new FrameLayout.LayoutParams(-2, -2, Gravity.TOP | Gravity.END);
        dl.setMargins(0, dp(28), dp(20), 0);
        card.addView(card.deleteStamp, dl);
        return card;
    }

    private TextView stamp(String label, int color, float rotation) {
        TextView t = text(label, 26, color);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setPadding(dp(12), dp(4), dp(12), dp(4));
        GradientDrawable g = new GradientDrawable();
        g.setColor(Color.argb(220, 255, 255, 255));
        g.setStroke(dp(3), color);
        g.setCornerRadius(dp(8));
        t.setBackground(g);
        t.setRotation(rotation);
        t.setAlpha(0f);
        return t;
    }

    private void attachSwipe(Card card) {
        final int slop = ViewConfiguration.get(this).getScaledTouchSlop();
        final float fling = dp(900);
        card.setOnTouchListener(new View.OnTouchListener() {
            float downX, downY;
            boolean dragging;
            VelocityTracker vt;

            @Override
            public boolean onTouch(View v, MotionEvent e) {
                if (animating) return true;
                switch (e.getActionMasked()) {
                    case MotionEvent.ACTION_DOWN:
                        downX = e.getRawX();
                        downY = e.getRawY();
                        dragging = false;
                        vt = VelocityTracker.obtain();
                        track(e);
                        return true;
                    case MotionEvent.ACTION_MOVE: {
                        track(e);
                        float dx = e.getRawX() - downX, dy = e.getRawY() - downY;
                        if (!dragging && Math.hypot(dx, dy) > slop) {
                            dragging = true;
                            v.getParent().requestDisallowInterceptTouchEvent(true);
                        }
                        if (dragging) drag(card, dx, dy);
                        return true;
                    }
                    case MotionEvent.ACTION_UP: {
                        track(e);
                        float vx = 0;
                        if (vt != null) {
                            vt.computeCurrentVelocity(1000);
                            vx = vt.getXVelocity();
                            vt.recycle();
                            vt = null;
                        }
                        float dx = e.getRawX() - downX;
                        if (!dragging) {
                            openFile(card.item);
                            return true;
                        }
                        float th = card.getWidth() * 0.28f;
                        if (dx > th || (vx > fling && dx > slop)) decide(true);
                        else if (dx < -th || (vx < -fling && dx < -slop)) decide(false);
                        else snapBack(card);
                        return true;
                    }
                    case MotionEvent.ACTION_CANCEL:
                        if (vt != null) {
                            vt.recycle();
                            vt = null;
                        }
                        snapBack(card);
                        return true;
                }
                return false;
            }

            private void track(MotionEvent e) {
                if (vt == null) return;
                // 카드가 움직이므로 화면 기준 좌표로 속도를 잰다
                MotionEvent copy = MotionEvent.obtain(e);
                copy.setLocation(e.getRawX(), e.getRawY());
                vt.addMovement(copy);
                copy.recycle();
            }
        });
    }

    private void drag(Card card, float dx, float dy) {
        float w = Math.max(1, card.getWidth());
        card.setTranslationX(dx);
        card.setTranslationY(dy * 0.25f);
        card.setRotation(dx / w * 14f);
        float p = Math.min(1f, Math.abs(dx) / (w * 0.28f));
        card.keepStamp.setAlpha(dx > 0 ? p : 0f);
        card.deleteStamp.setAlpha(dx < 0 ? p : 0f);
        if (nextCard != null) {
            float s = 0.94f + 0.06f * p;
            nextCard.setScaleX(s);
            nextCard.setScaleY(s);
        }
    }

    private void snapBack(Card card) {
        card.animate().translationX(0).translationY(0).rotation(0).setDuration(180).start();
        card.keepStamp.animate().alpha(0).setDuration(180).start();
        card.deleteStamp.animate().alpha(0).setDuration(180).start();
        if (nextCard != null) nextCard.animate().scaleX(0.94f).scaleY(0.94f).setDuration(180).start();
    }

    /** keep=true 남기기(오른쪽), false 삭제함으로(왼쪽) */
    private boolean decide(boolean keep) {
        if (topCard == null) return false;
        if (animating) return true;
        animating = true;
        Card card = topCard;
        FileItem item = card.item;
        (keep ? card.keepStamp : card.deleteStamp).setAlpha(1f);
        float out = (keep ? 1 : -1) * cardArea.getWidth() * 1.4f;
        int ms = fast ? 70 : 220;
        if (nextCard != null) nextCard.animate().scaleX(1f).scaleY(1f).setDuration(ms).start();
        card.animate()
                .translationX(out)
                .translationY(card.getTranslationY() + dp(40))
                .rotation(keep ? 22 : -22)
                .setDuration(ms)
                .withEndAction(() -> {
                    if (keep) store.keep(item);
                    else store.addTrash(item.path);
                    history.push(new Decision(item, keep));
                    pos++;
                    animating = false;
                    updateTrashTab();
                    renderCards();
                })
                .start();
        return true;
    }

    private boolean undo() {
        if (animating) return true;
        Decision d = history.poll();
        if (d == null) {
            if (!fast) toast("되돌릴 게 없어요.");
            return false;
        }
        if (d.keep) store.unkeep(d.item);
        else store.removeTrash(Collections.singleton(d.item.path));
        if (pos > 0 && queue.get(pos - 1) == d.item) pos--;
        else queue.add(pos, d.item);
        updateTrashTab();
        renderCards();
        if (topCard != null) {
            topCard.setTranslationX((d.keep ? 1 : -1) * cardArea.getWidth());
            topCard.setRotation(d.keep ? 16 : -16);
            topCard.animate().translationX(0).rotation(0).setDuration(fast ? 70 : 220).start();
        }
        return true;
    }

    interface Action {
        /** 계속 반복해도 되면 true (더 넘길 카드가 없으면 false) */
        boolean run();
    }

    /** 한 번 누르면 한 번, 꾹 누르고 있으면 점점 빠르게 타다닥 반복한다. */
    private void repeatOnHold(View button, Action action) {
        Handler h = new Handler(Looper.getMainLooper());
        int[] count = {0};
        boolean[] repeated = {false};
        Runnable tick = new Runnable() {
            @Override
            public void run() {
                repeated[0] = true;
                fast = true;
                if (!action.run()) {
                    fast = false;
                    return;
                }
                count[0]++;
                button.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
                h.postDelayed(this, Math.max(90, 260 - count[0] * 25L));
            }
        };
        button.setOnTouchListener((v, e) -> {
            switch (e.getActionMasked()) {
                case MotionEvent.ACTION_DOWN:
                    count[0] = 0;
                    repeated[0] = false;
                    v.animate().scaleX(0.88f).scaleY(0.88f).setDuration(80).start();
                    h.postDelayed(tick, 400);
                    return true;
                case MotionEvent.ACTION_UP:
                case MotionEvent.ACTION_CANCEL:
                    h.removeCallbacks(tick);
                    v.animate().scaleX(1f).scaleY(1f).setDuration(80).start();
                    boolean wasRepeating = repeated[0];
                    fast = false;
                    if (e.getActionMasked() == MotionEvent.ACTION_UP && !wasRepeating) action.run();
                    return true;
            }
            return true;
        });
    }

    private TextView chip(String label, boolean on) {
        TextView t = text(label, 13, on ? Color.WHITE : TEXT1);
        t.setPadding(dp(12), dp(7), dp(12), dp(7));
        t.setBackground(round(on ? ACCENT : Color.WHITE, 16, on ? 0 : LINE));
        return t;
    }

    private void pickMinSize() {
        long mb = 1024L * 1024;
        long[] steps = {0, mb, 10 * mb, 50 * mb, 100 * mb, 500 * mb, 1024 * mb};
        String[] labels = new String[steps.length + 1];
        for (int i = 0; i < steps.length; i++) labels[i] = steps[i] == 0 ? "크기 상관없이 전체" : fmtSize(steps[i]) + " 이상";
        labels[steps.length] = "직접 입력…";
        new AlertDialog.Builder(this)
                .setTitle("이 크기 이상인 파일만 보기")
                .setItems(labels, (d, which) -> {
                    if (which < steps.length) {
                        store.setMinSize(steps[which]);
                        applyFilter();
                        return;
                    }
                    EditText input = new EditText(this);
                    input.setInputType(InputType.TYPE_CLASS_NUMBER | InputType.TYPE_NUMBER_FLAG_DECIMAL);
                    input.setHint("예: 20");
                    FrameLayout wrap = new FrameLayout(this);
                    wrap.setPadding(dp(24), dp(8), dp(24), 0);
                    wrap.addView(input);
                    new AlertDialog.Builder(this)
                            .setTitle("몇 MB 이상?")
                            .setView(wrap)
                            .setNegativeButton("취소", null)
                            .setPositiveButton("적용", (d2, w2) -> {
                                try {
                                    double v = Double.parseDouble(input.getText().toString().trim());
                                    store.setMinSize(Math.max(0, Math.round(v * mb)));
                                    applyFilter();
                                } catch (NumberFormatException ex) {
                                    toast("숫자를 넣어 주세요.");
                                }
                            })
                            .show();
                })
                .show();
    }

    private void updateTrashTab() {
        int n = store.trashCount();
        tabTrash.setText(n > 0 ? "삭제함 " + fmtCount(n) : "삭제함");
    }

    // ---------- 파일 열어 보기 ----------
    private void openFile(FileItem f) {
        String mime = f.ext.isEmpty() ? null : MimeTypeMap.getSingleton().getMimeTypeFromExtension(f.ext);
        if (mime == null) mime = "*/*";
        Uri uri = mediaUri(f);
        if (uri == null) {
            toast("이 파일은 미리 열어 볼 수 없어요.");
            return;
        }
        Intent i = new Intent(Intent.ACTION_VIEW);
        i.setDataAndType(uri, mime);
        i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        try {
            startActivity(i);
        } catch (ActivityNotFoundException e) {
            toast("이 파일을 열 수 있는 앱이 없어요.");
        }
    }

    /** 다른 앱에 넘겨줄 수 있는 미디어 저장소 주소를 찾는다. */
    private Uri mediaUri(FileItem f) {
        Uri files = MediaStore.Files.getContentUri("external");
        try (Cursor c = getContentResolver().query(files,
                new String[]{MediaStore.Files.FileColumns._ID},
                MediaStore.Files.FileColumns.DATA + "=?", new String[]{f.path}, null)) {
            if (c == null || !c.moveToFirst()) return null;
            long id = c.getLong(0);
            Uri base;
            switch (f.type) {
                case IMAGE: base = MediaStore.Images.Media.EXTERNAL_CONTENT_URI; break;
                case VIDEO: base = MediaStore.Video.Media.EXTERNAL_CONTENT_URI; break;
                case AUDIO: base = MediaStore.Audio.Media.EXTERNAL_CONTENT_URI; break;
                default: base = files;
            }
            return ContentUris.withAppendedId(base, id);
        } catch (Exception e) {
            return null;
        }
    }

    // ---------- 삭제함 화면 ----------
    private void renderTrash() {
        trashItems = new ArrayList<>();
        List<String> gone = new ArrayList<>();
        for (String p : store.trashPaths()) {
            File f = new File(p);
            if (f.isFile()) trashItems.add(FileItem.of(f));
            else gone.add(p);
        }
        if (!gone.isEmpty()) {
            store.removeTrash(gone);
            updateTrashTab();
        }
        Collections.sort(trashItems, OLDEST_FIRST);
        Set<String> paths = new HashSet<>();
        for (FileItem f : trashItems) paths.add(f.path);
        selected.retainAll(paths);

        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        content.addView(box, new FrameLayout.LayoutParams(-1, -1));

        if (trashItems.isEmpty()) {
            TextView t = text("🗑\n\n삭제함이 비어 있어요.\n고르기 화면에서 왼쪽으로 넘긴 파일이 여기에 모여요.", 16, TEXT2);
            t.setGravity(Gravity.CENTER);
            box.addView(t, new LinearLayout.LayoutParams(-1, -1));
            return;
        }

        LinearLayout bar = new LinearLayout(this);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        bar.setPadding(dp(12), 0, dp(20), dp(4));
        CheckBox all = new CheckBox(this);
        all.setText("모두 선택");
        all.setTextSize(15);
        all.setTextColor(TEXT1);
        bar.addView(all, new LinearLayout.LayoutParams(0, -2, 1));
        TextView summary = text("", 13, TEXT2);
        summary.setGravity(Gravity.END);
        bar.addView(summary);
        box.addView(bar);

        ListView list = new ListView(this);
        list.setDivider(new ColorDrawable(Color.TRANSPARENT));
        list.setDividerHeight(dp(6));
        list.setPadding(dp(12), 0, dp(12), 0);
        list.setClipToPadding(false);
        box.addView(list, new LinearLayout.LayoutParams(-1, 0, 1));

        LinearLayout bottom = new LinearLayout(this);
        bottom.setPadding(dp(16), dp(10), dp(16), dp(20));
        Button restore = bigButton("남기기로 빼기", TEXT2);
        Button delete = bigButton("선택 삭제", DELETE);
        bottom.addView(restore, new LinearLayout.LayoutParams(0, -2, 1));
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(0, -2, 1.4f);
        dlp.leftMargin = dp(10);
        bottom.addView(delete, dlp);
        box.addView(bottom);

        TrashAdapter adapter = new TrashAdapter();
        list.setAdapter(adapter);

        Runnable refresh = () -> {
            long selSize = 0, allSize = 0;
            for (FileItem f : trashItems) {
                allSize += f.size;
                if (selected.contains(f.path)) selSize += f.size;
            }
            int n = selected.size();
            all.setChecked(n == trashItems.size());
            summary.setText(n > 0
                    ? fmtCount(n) + "개 선택 · " + fmtSize(selSize)
                    : "전체 " + fmtCount(trashItems.size()) + "개 · " + fmtSize(allSize));
            delete.setText(n > 0 ? "선택 삭제 (" + fmtCount(n) + ")" : "선택 삭제");
            delete.setEnabled(n > 0);
            delete.setAlpha(n > 0 ? 1f : 0.4f);
            restore.setEnabled(n > 0);
            restore.setAlpha(n > 0 ? 1f : 0.4f);
            adapter.notifyDataSetChanged();
        };
        adapter.onToggle = refresh;
        all.setOnClickListener(v -> {
            if (all.isChecked()) for (FileItem f : trashItems) selected.add(f.path);
            else selected.clear();
            refresh.run();
        });
        restore.setOnClickListener(v -> restoreSelected());
        delete.setOnClickListener(v -> confirmDelete());
        refresh.run();
    }

    private final class TrashAdapter extends BaseAdapter {
        Runnable onToggle;

        @Override
        public int getCount() {
            return trashItems.size();
        }

        @Override
        public Object getItem(int i) {
            return trashItems.get(i);
        }

        @Override
        public long getItemId(int i) {
            return i;
        }

        private final class Holder {
            String path;
            ImageView image;
            TextView icon;
            TextView name;
            TextView meta;
            CheckBox check;
        }

        @Override
        public View getView(int i, View view, ViewGroup parent) {
            Holder h;
            if (view == null) {
                LinearLayout row = new LinearLayout(MainActivity.this);
                row.setGravity(Gravity.CENTER_VERTICAL);
                row.setPadding(dp(10), dp(8), dp(4), dp(8));
                FrameLayout thumb = new FrameLayout(MainActivity.this);
                thumb.setBackground(round(Color.rgb(236, 235, 231), 10, 0));
                thumb.setClipToOutline(true);
                h = new Holder();
                h.icon = text("", 22, TEXT2);
                h.icon.setGravity(Gravity.CENTER);
                thumb.addView(h.icon, new FrameLayout.LayoutParams(-1, -1));
                h.image = new ImageView(MainActivity.this);
                h.image.setScaleType(ImageView.ScaleType.CENTER_CROP);
                thumb.addView(h.image, new FrameLayout.LayoutParams(-1, -1));
                row.addView(thumb, new LinearLayout.LayoutParams(dp(60), dp(60)));

                LinearLayout texts = new LinearLayout(MainActivity.this);
                texts.setOrientation(LinearLayout.VERTICAL);
                texts.setPadding(dp(12), 0, dp(4), 0);
                h.name = text("", 15, TEXT1);
                h.name.setSingleLine(true);
                h.name.setEllipsize(TextUtils.TruncateAt.MIDDLE);
                texts.addView(h.name);
                h.meta = text("", 12, TEXT2);
                h.meta.setMaxLines(2);
                h.meta.setEllipsize(TextUtils.TruncateAt.END);
                texts.addView(h.meta);
                row.addView(texts, new LinearLayout.LayoutParams(0, -2, 1));

                h.check = new CheckBox(MainActivity.this);
                h.check.setClickable(false);
                h.check.setFocusable(false);
                row.addView(h.check);
                row.setTag(h);
                view = row;
            } else {
                h = (Holder) view.getTag();
            }
            FileItem f = trashItems.get(i);
            boolean on = selected.contains(f.path);
            view.setBackground(round(on ? Color.rgb(253, 236, 236) : Color.WHITE, 12, 0));
            h.name.setText(f.name);
            h.meta.setText(fmtDate(f.modified) + " · " + fmtSize(f.size) + "\n" + shortFolder(f.folder()));
            h.check.setChecked(on);
            if (!f.path.equals(h.path)) {
                h.path = f.path;
                h.image.setImageDrawable(null);
                h.icon.setText(f.type.icon);
                h.icon.setVisibility(View.VISIBLE);
                thumbs.load(f, dp(60), b -> {
                    if (b != null && f.path.equals(h.path)) {
                        h.image.setImageBitmap(b);
                        h.icon.setVisibility(View.GONE);
                    }
                });
            }
            view.setOnClickListener(v -> {
                if (!selected.remove(f.path)) selected.add(f.path);
                if (onToggle != null) onToggle.run();
            });
            view.setOnLongClickListener(v -> {
                openFile(f);
                return true;
            });
            return view;
        }
    }

    /** 고른 파일을 삭제함에서 빼고 남기기로 기록한다. */
    private void restoreSelected() {
        List<String> paths = new ArrayList<>(selected);
        if (paths.isEmpty()) return;
        for (FileItem f : trashItems) if (selected.contains(f.path)) store.keep(f);
        store.removeTrash(paths);
        selected.clear();
        history.clear();
        toast(fmtCount(paths.size()) + "개를 남기기로 옮겼어요.");
        render();
    }

    private void confirmDelete() {
        List<FileItem> targets = new ArrayList<>();
        long total = 0;
        for (FileItem f : trashItems) {
            if (selected.contains(f.path)) {
                targets.add(f);
                total += f.size;
            }
        }
        if (targets.isEmpty()) return;
        new AlertDialog.Builder(this)
                .setTitle(fmtCount(targets.size()) + "개 파일을 지울까요?")
                .setMessage(fmtSize(total) + "를 비워요.\n휴대폰에서 완전히 지워지며 되돌릴 수 없어요.")
                .setNegativeButton("취소", null)
                .setPositiveButton("삭제", (d, w) -> deleteFiles(targets))
                .show();
    }

    private void deleteFiles(List<FileItem> targets) {
        AlertDialog progress = new AlertDialog.Builder(this)
                .setMessage("지우는 중…")
                .setCancelable(false)
                .show();
        new Thread(() -> {
            List<String> done = new ArrayList<>();
            long freed = 0;
            int failed = 0;
            for (FileItem f : targets) {
                File file = new File(f.path);
                if (!file.exists() || file.delete()) {
                    done.add(f.path);
                    freed += f.size;
                } else {
                    failed++;
                }
            }
            // 갤러리 같은 다른 앱에서도 사라지도록 미디어 목록을 갱신한다
            if (!done.isEmpty()) {
                MediaScannerConnection.scanFile(getApplicationContext(), done.toArray(new String[0]), null, null);
            }
            long freedFinal = freed;
            int failedFinal = failed;
            runOnUiThread(() -> {
                progress.dismiss();
                store.removeTrash(done);
                selected.removeAll(done);
                // 지운 파일이 필터를 바꿀 때 다시 나오지 않도록 검색 결과에서도 뺀다
                if (allFiles != null) {
                    Set<String> gone = new HashSet<>(done);
                    List<FileItem> keep = new ArrayList<>();
                    for (FileItem f : allFiles) if (!gone.contains(f.path)) keep.add(f);
                    allFiles = keep;
                }
                history.clear();
                String msg = fmtCount(done.size()) + "개 지웠어요 · " + fmtSize(freedFinal) + " 확보";
                if (failedFinal > 0) msg += "\n" + fmtCount(failedFinal) + "개는 지우지 못했어요.";
                toast(msg);
                render();
            });
        }).start();
    }

    // ---------- 설정 ----------
    private void showSettings() {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(24), dp(8), dp(24), 0);
        box.addView(text("보여 줄 파일 종류", 14, TEXT2));
        Set<FileItem.Type> types = store.types();
        List<CheckBox> boxes = new ArrayList<>();
        for (FileItem.Type t : FileItem.Type.values()) {
            CheckBox cb = new CheckBox(this);
            cb.setText(t.icon + "  " + t.label);
            cb.setChecked(types.contains(t));
            cb.setTag(t);
            boxes.add(cb);
            box.addView(cb);
        }
        box.addView(space(8));
        CheckBox hidden = new CheckBox(this);
        hidden.setText("숨김 파일(이름이 . 으로 시작)도 보기");
        hidden.setChecked(store.showHidden());
        box.addView(hidden);
        box.addView(space(8));
        int kept = store.keptCount();
        Button reset = new Button(this);
        reset.setText("남기기 기록 지우기 (" + fmtCount(kept) + "개)");
        reset.setAllCaps(false);
        reset.setEnabled(kept > 0);
        box.addView(reset);
        TextView note = text("남기기로 고른 파일은 다음에 다시 나오지 않아요. 기록을 지우면 처음부터 다시 볼 수 있어요.", 12, TEXT2);
        box.addView(note);
        ScrollView scroll = new ScrollView(this);
        scroll.addView(box);

        AlertDialog dialog = new AlertDialog.Builder(this)
                .setTitle("설정")
                .setView(scroll)
                .setNegativeButton("닫기", null)
                .setNeutralButton("다시 검색", (d, w) -> {
                    trashScreen = false;
                    startScan();
                })
                .setPositiveButton("적용", (d, w) -> {
                    Set<FileItem.Type> on = EnumSet.noneOf(FileItem.Type.class);
                    for (CheckBox cb : boxes) if (cb.isChecked()) on.add((FileItem.Type) cb.getTag());
                    store.setTypes(on);
                    boolean hiddenChanged = hidden.isChecked() != store.showHidden();
                    store.setShowHidden(hidden.isChecked());
                    trashScreen = false;
                    if (hiddenChanged || allFiles == null) startScan();
                    else applyFilter();
                })
                .create();
        reset.setOnClickListener(v -> new AlertDialog.Builder(this)
                .setMessage("남기기 기록 " + fmtCount(kept) + "개를 지우고 다시 검색할까요? 파일은 지워지지 않아요.")
                .setNegativeButton("취소", null)
                .setPositiveButton("지우기", (d, w) -> {
                    store.clearKept();
                    dialog.dismiss();
                    trashScreen = false;
                    applyFilter();
                })
                .show());
        dialog.show();
    }

    // ---------- 표시 형식 ----------
    private static String fmtCount(long n) {
        return NumberFormat.getIntegerInstance(Locale.KOREA).format(n);
    }

    static String fmtSize(long b) {
        if (b < 1024) return b + " B";
        double v = b / 1024.0;
        String[] units = {"KB", "MB", "GB", "TB"};
        int u = 0;
        while (v >= 1024 && u < units.length - 1) {
            v /= 1024;
            u++;
        }
        return (v >= 100 ? String.format(Locale.US, "%.0f", v) : String.format(Locale.US, "%.1f", v)) + " " + units[u];
    }

    private static String fmtDate(long t) {
        if (t <= 0) return "날짜 모름";
        return new SimpleDateFormat("yyyy.MM.dd HH:mm", Locale.KOREA).format(new Date(t));
    }

    private static String fmtAgo(long t) {
        if (t <= 0) return "";
        long days = (System.currentTimeMillis() - t) / 86_400_000L;
        if (days < 1) return "오늘";
        if (days < 31) return days + "일 전";
        if (days < 365) return (days / 30) + "개월 전";
        long y = days / 365, m = (days % 365) / 30;
        return m > 0 ? y + "년 " + m + "개월 전" : y + "년 전";
    }

    private String shortFolder(String folder) {
        String root = Environment.getExternalStorageDirectory().getAbsolutePath();
        if (folder.equals(root)) return "내장 저장공간";
        if (folder.startsWith(root + "/")) return "내장 저장공간/" + folder.substring(root.length() + 1);
        return folder;
    }

    // ---------- 화면 부품 ----------
    private int dp(float v) {
        return Math.round(TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, getResources().getDisplayMetrics()));
    }

    private TextView text(String s, float sp, int color) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(sp);
        t.setTextColor(color);
        return t;
    }

    private View space(int h) {
        View v = new View(this);
        v.setLayoutParams(new LinearLayout.LayoutParams(1, dp(h)));
        return v;
    }

    private GradientDrawable round(int color, int radiusDp, int strokeColor) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radiusDp));
        if (strokeColor != 0) g.setStroke(dp(1), strokeColor);
        return g;
    }

    private Button bigButton(String label, int color) {
        Button b = new Button(this);
        b.setText(label);
        b.setAllCaps(false);
        b.setTextSize(16);
        b.setTypeface(Typeface.DEFAULT_BOLD);
        b.setTextColor(Color.WHITE);
        b.setBackground(round(color, 14, 0));
        b.setStateListAnimator(null);
        b.setMinHeight(dp(52));
        return b;
    }

    private Button circleButton(String label, int color, int sizeDp) {
        Button b = new Button(this);
        b.setText(label);
        b.setAllCaps(false);
        b.setTextSize(sizeDp > 60 ? 28 : 22);
        b.setTypeface(Typeface.DEFAULT_BOLD);
        b.setTextColor(color);
        b.setPadding(0, 0, 0, 0);
        GradientDrawable g = new GradientDrawable();
        g.setShape(GradientDrawable.OVAL);
        g.setColor(Color.WHITE);
        g.setStroke(dp(2), color);
        b.setBackground(g);
        b.setElevation(dp(2));
        b.setLayoutParams(new LinearLayout.LayoutParams(dp(sizeDp), dp(sizeDp)));
        b.setMinWidth(0);
        b.setMinHeight(0);
        b.setMinimumWidth(0);
        b.setMinimumHeight(0);
        return b;
    }

    private void toast(String s) {
        Toast.makeText(this, s, Toast.LENGTH_SHORT).show();
    }
}
