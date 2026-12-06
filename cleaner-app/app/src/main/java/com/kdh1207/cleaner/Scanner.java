package com.kdh1207.cleaner;

import java.io.File;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;

/** 저장공간을 훑어서 파일 목록을 만든다. */
final class Scanner {
    interface Progress {
        void found(int count);
    }

    static List<FileItem> scan(List<File> roots, boolean hidden, Progress progress) {
        List<FileItem> out = new ArrayList<>();
        ArrayDeque<File> dirs = new ArrayDeque<>();
        for (File r : roots) dirs.push(r);
        int visited = 0;
        while (!dirs.isEmpty()) {
            File dir = dirs.pop();
            File[] list = dir.listFiles();
            if (list == null) continue;
            if (++visited > 200000) break; // 링크가 꼬여 끝나지 않는 경우를 막는다
            for (File f : list) {
                String name = f.getName();
                if (!hidden && name.startsWith(".")) continue;
                if (f.isDirectory()) {
                    if (skipDir(f)) continue;
                    dirs.push(f);
                } else if (f.isFile()) {
                    out.add(new FileItem(f.getAbsolutePath(), name, f.length(), f.lastModified()));
                    if (out.size() % 300 == 0) progress.found(out.size());
                }
            }
        }
        progress.found(out.size());
        return out;
    }

    /** 다른 앱의 내부 데이터(Android/data, Android/obb)는 건드리지 않는다. */
    private static boolean skipDir(File f) {
        String p = f.getAbsolutePath();
        return p.endsWith("/Android/data") || p.endsWith("/Android/obb");
    }
}
