package com.kdh1207.cleaner;

import java.io.File;
import java.util.Locale;

/** 휴대폰 안의 파일 하나 */
final class FileItem {
    enum Type {
        IMAGE("사진", "🖼"),
        VIDEO("동영상", "🎬"),
        AUDIO("음악·녹음", "🎵"),
        DOC("문서", "📄"),
        ARCHIVE("압축·설치 파일", "📦"),
        OTHER("기타", "📁");

        final String label;
        final String icon;

        Type(String label, String icon) {
            this.label = label;
            this.icon = icon;
        }
    }

    final String path;
    final String name;
    final String ext;
    final long size;
    final long modified;
    final Type type;

    FileItem(String path, String name, long size, long modified) {
        this.path = path;
        this.name = name;
        this.size = size;
        this.modified = modified;
        int dot = name.lastIndexOf('.');
        this.ext = dot > 0 && dot < name.length() - 1 ? name.substring(dot + 1).toLowerCase(Locale.ROOT) : "";
        this.type = typeOf(ext);
    }

    static FileItem of(File f) {
        return new FileItem(f.getAbsolutePath(), f.getName(), f.length(), f.lastModified());
    }

    /** 남기기로 고른 기록의 키. 파일이 바뀌면(수정 시각이 달라지면) 다시 보여준다. */
    String key() {
        return path + "|" + modified;
    }

    String folder() {
        int i = path.lastIndexOf('/');
        return i > 0 ? path.substring(0, i) : "/";
    }

    static Type typeOf(String e) {
        switch (e) {
            case "jpg": case "jpeg": case "png": case "gif": case "webp": case "heic": case "heif":
            case "bmp": case "dng": case "raw": case "avif":
                return Type.IMAGE;
            case "mp4": case "mkv": case "mov": case "avi": case "3gp": case "webm": case "m4v":
            case "wmv": case "flv": case "ts":
                return Type.VIDEO;
            case "mp3": case "m4a": case "aac": case "wav": case "flac": case "ogg": case "opus":
            case "amr": case "wma": case "mid": case "3ga":
                return Type.AUDIO;
            case "pdf": case "doc": case "docx": case "xls": case "xlsx": case "ppt": case "pptx":
            case "txt": case "hwp": case "hwpx": case "csv": case "rtf": case "odt": case "ods":
            case "odp": case "md": case "epub": case "json": case "xml": case "html": case "htm":
                return Type.DOC;
            case "zip": case "rar": case "7z": case "tar": case "gz": case "apk": case "apks":
            case "xapk": case "obb":
                return Type.ARCHIVE;
            default:
                return Type.OTHER;
        }
    }
}
