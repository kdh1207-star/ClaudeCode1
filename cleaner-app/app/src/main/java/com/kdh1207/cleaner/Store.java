package com.kdh1207.cleaner;

import android.content.Context;
import android.content.SharedPreferences;

import org.json.JSONArray;
import org.json.JSONException;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.EnumSet;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/** 고른 결과(남기기 기록, 삭제함)와 설정. 앱을 껐다 켜도 남는다. */
final class Store {
    private final SharedPreferences sp;
    private final Set<String> kept;
    private final LinkedHashSet<String> trash = new LinkedHashSet<>();

    Store(Context c) {
        sp = c.getSharedPreferences("cleaner", Context.MODE_PRIVATE);
        kept = new HashSet<>(sp.getStringSet("kept", Collections.emptySet()));
        try {
            JSONArray a = new JSONArray(sp.getString("trash", "[]"));
            for (int i = 0; i < a.length(); i++) trash.add(a.getString(i));
        } catch (JSONException ignored) {
        }
    }

    // ---------- 남기기 ----------
    boolean isKept(FileItem f) {
        return kept.contains(f.key());
    }

    void keep(FileItem f) {
        kept.add(f.key());
        saveKept();
    }

    void unkeep(FileItem f) {
        kept.remove(f.key());
        saveKept();
    }

    int keptCount() {
        return kept.size();
    }

    void clearKept() {
        kept.clear();
        saveKept();
    }

    private void saveKept() {
        sp.edit().putStringSet("kept", new HashSet<>(kept)).apply();
    }

    // ---------- 삭제함 ----------
    boolean inTrash(String path) {
        return trash.contains(path);
    }

    void addTrash(String path) {
        trash.add(path);
        saveTrash();
    }

    void removeTrash(Collection<String> paths) {
        trash.removeAll(paths);
        saveTrash();
    }

    List<String> trashPaths() {
        return new ArrayList<>(trash);
    }

    int trashCount() {
        return trash.size();
    }

    private void saveTrash() {
        sp.edit().putString("trash", new JSONArray(trash).toString()).apply();
    }

    // ---------- 설정 ----------
    Set<FileItem.Type> types() {
        Set<String> names = sp.getStringSet("types", null);
        if (names == null) return EnumSet.allOf(FileItem.Type.class);
        Set<FileItem.Type> out = EnumSet.noneOf(FileItem.Type.class);
        for (String n : names) {
            try {
                out.add(FileItem.Type.valueOf(n));
            } catch (IllegalArgumentException ignored) {
            }
        }
        return out;
    }

    void setTypes(Set<FileItem.Type> types) {
        Set<String> names = new HashSet<>();
        for (FileItem.Type t : types) names.add(t.name());
        sp.edit().putStringSet("types", names).apply();
    }

    /** 이 크기(바이트) 이상인 파일만 보여 준다. 0 이면 전체. */
    long minSize() {
        return sp.getLong("minSize", 0);
    }

    void setMinSize(long bytes) {
        sp.edit().putLong("minSize", bytes).apply();
    }

    boolean showHidden() {
        return sp.getBoolean("hidden", false);
    }

    void setShowHidden(boolean on) {
        sp.edit().putBoolean("hidden", on).apply();
    }
}
