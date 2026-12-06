package com.kdh1207.cleaner;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.Matrix;
import android.graphics.pdf.PdfRenderer;
import android.media.ExifInterface;
import android.media.ThumbnailUtils;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.os.ParcelFileDescriptor;
import android.provider.MediaStore;
import android.util.LruCache;
import android.util.Size;

import java.io.File;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** 사진·동영상·음악(앨범 표지)·PDF 미리보기 그림을 뒤에서 만들어 둔다. */
final class Thumbs {
    interface Callback {
        void done(Bitmap bitmap);
    }

    private final LruCache<String, Bitmap> cache;
    private final ExecutorService pool = Executors.newFixedThreadPool(3);
    private final Handler main = new Handler(Looper.getMainLooper());

    Thumbs() {
        int max = (int) Math.min(Runtime.getRuntime().maxMemory() / 6, 96L * 1024 * 1024);
        cache = new LruCache<String, Bitmap>(max) {
            @Override
            protected int sizeOf(String key, Bitmap b) {
                return b.getByteCount();
            }
        };
    }

    static boolean hasPreview(FileItem f) {
        switch (f.type) {
            case IMAGE: case VIDEO: return true;
            case AUDIO: return Build.VERSION.SDK_INT >= 29;
            case DOC: return "pdf".equals(f.ext);
            default: return false;
        }
    }

    void load(FileItem f, int px, Callback cb) {
        if (!hasPreview(f)) {
            cb.done(null);
            return;
        }
        String key = f.path + "@" + px;
        Bitmap hit = cache.get(key);
        if (hit != null) {
            cb.done(hit);
            return;
        }
        pool.execute(() -> {
            Bitmap b = null;
            try {
                b = make(f, px);
            } catch (Throwable ignored) {
            }
            if (b != null) cache.put(key, b);
            Bitmap result = b;
            main.post(() -> cb.done(result));
        });
    }

    private static Bitmap make(FileItem f, int px) throws Exception {
        File file = new File(f.path);
        Size size = new Size(px, px);
        switch (f.type) {
            case IMAGE:
                if (Build.VERSION.SDK_INT >= 29) return ThumbnailUtils.createImageThumbnail(file, size, null);
                return decodeImage(f.path, px);
            case VIDEO:
                if (Build.VERSION.SDK_INT >= 29) return ThumbnailUtils.createVideoThumbnail(file, size, null);
                return ThumbnailUtils.createVideoThumbnail(f.path, MediaStore.Images.Thumbnails.MINI_KIND);
            case AUDIO:
                if (Build.VERSION.SDK_INT >= 29) return ThumbnailUtils.createAudioThumbnail(file, size, null);
                return null;
            case DOC:
                return pdf(file, px);
            default:
                return null;
        }
    }

    private static Bitmap decodeImage(String path, int px) throws Exception {
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inJustDecodeBounds = true;
        BitmapFactory.decodeFile(path, o);
        if (o.outWidth <= 0 || o.outHeight <= 0) return null;
        int sample = 1;
        while (o.outWidth / (sample * 2) >= px && o.outHeight / (sample * 2) >= px) sample *= 2;
        o = new BitmapFactory.Options();
        o.inSampleSize = sample;
        Bitmap b = BitmapFactory.decodeFile(path, o);
        if (b == null) return null;
        int rotate;
        switch (new ExifInterface(path).getAttributeInt(ExifInterface.TAG_ORIENTATION, ExifInterface.ORIENTATION_NORMAL)) {
            case ExifInterface.ORIENTATION_ROTATE_90: rotate = 90; break;
            case ExifInterface.ORIENTATION_ROTATE_180: rotate = 180; break;
            case ExifInterface.ORIENTATION_ROTATE_270: rotate = 270; break;
            default: rotate = 0;
        }
        if (rotate == 0) return b;
        Matrix m = new Matrix();
        m.postRotate(rotate);
        return Bitmap.createBitmap(b, 0, 0, b.getWidth(), b.getHeight(), m, true);
    }

    private static Bitmap pdf(File file, int px) throws Exception {
        try (ParcelFileDescriptor fd = ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY);
             PdfRenderer r = new PdfRenderer(fd)) {
            if (r.getPageCount() == 0) return null;
            try (PdfRenderer.Page page = r.openPage(0)) {
                float s = (float) px / Math.max(page.getWidth(), page.getHeight());
                int w = Math.max(1, Math.round(page.getWidth() * s));
                int h = Math.max(1, Math.round(page.getHeight() * s));
                Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
                b.eraseColor(Color.WHITE);
                page.render(b, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY);
                return b;
            }
        }
    }
}
