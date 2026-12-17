package com.silentseas.game.voice;

import java.util.Random;

/**
 * v6.89.0 승조원 목소리의 소리 자리.
 *  - trim : 모델이 앞뒤에 붙이는 무음(앞쪽 0.4~0.5초)을 잘라 보고가 바로 들리게 한다.
 *  - room : 발령소 안에서 곁에서 말하는 소리 — 강철 선체의 짧은 이른 반사와 아주 짧은 잔향.
 *  - phone: 함내 전화 — 380~3100Hz 대역, 1.7kHz 부근 강조, 가벼운 포화, 송수화기 공명, 회선 잡음, 키 소리.
 * 출력 크기는 원래 소리의 RMS 에 맞춘다(효과 때문에 작아지거나 커지지 않게).
 */
final class VoiceFx {
    private VoiceFx() {}

    static String normalize(String fx) {
        if ("phone".equals(fx) || "room".equals(fx)) return fx;
        return "dry";
    }

    static float[] apply(float[] x, int sr, String fx) {
        if (x == null || x.length < 64) return x;
        if ("phone".equals(fx)) return phone(x, sr);
        if ("room".equals(fx)) return room(x, sr);
        return x;
    }

    static float[] trim(float[] x, int sr) {
        if (x == null || x.length < sr / 10) return x;
        int fr = Math.max(1, sr / 100);
        int n = x.length / fr, first = -1, last = -1;
        for (int i = 0; i < n; i++) {
            double e = 0;
            for (int k = i * fr; k < (i + 1) * fr; k++) e += x[k] * x[k];
            if (Math.sqrt(e / fr) > 0.0025) { if (first < 0) first = i; last = i; }
        }
        if (first < 0) return x;
        int a = Math.max(0, first * fr - (int) (sr * 0.03f));
        int b = Math.min(x.length, (last + 1) * fr + (int) (sr * 0.08f));
        if (b - a < fr * 4) return x;
        float[] y = new float[b - a];
        System.arraycopy(x, a, y, 0, y.length);
        int fl = Math.min(y.length / 4, (int) (sr * 0.008f));
        for (int i = 0; i < fl; i++) { float g = i / (float) fl; y[i] *= g; y[y.length - 1 - i] *= g; }
        return y;
    }

    /* ---------- 2차 필터 (RBJ) ---------- */
    private static final class Biquad {
        final double b0, b1, b2, a1, a2;
        double x1, x2, y1, y2;
        Biquad(String kind, double f, double q, double gdb, int sr) {
            double w = 2 * Math.PI * f / sr, c = Math.cos(w), s = Math.sin(w), al = s / (2 * q), A = Math.pow(10, gdb / 40);
            double B0, B1, B2, A0, A1, A2;
            if ("lp".equals(kind)) { B0 = (1 - c) / 2; B1 = 1 - c; B2 = (1 - c) / 2; A0 = 1 + al; A1 = -2 * c; A2 = 1 - al; }
            else if ("hp".equals(kind)) { B0 = (1 + c) / 2; B1 = -(1 + c); B2 = (1 + c) / 2; A0 = 1 + al; A1 = -2 * c; A2 = 1 - al; }
            else { B0 = 1 + al * A; B1 = -2 * c; B2 = 1 - al * A; A0 = 1 + al / A; A1 = -2 * c; A2 = 1 - al / A; }
            b0 = B0 / A0; b1 = B1 / A0; b2 = B2 / A0; a1 = A1 / A0; a2 = A2 / A0;
        }
        double step(double x) {
            double v = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
            x2 = x1; x1 = x; y2 = y1; y1 = v; return v;
        }
        void run(float[] a) { for (int i = 0; i < a.length; i++) a[i] = (float) step(a[i]); }
    }

    private static double rms(float[] a) {
        double e = 0; for (float v : a) e += v * v; return Math.sqrt(e / Math.max(1, a.length)) + 1e-9;
    }

    private static float[] pad(float[] x, int before, int after) {
        float[] y = new float[before + x.length + after];
        System.arraycopy(x, 0, y, before, x.length);
        return y;
    }

    private static float[] room(float[] x0, int sr) {
        double ref = rms(x0);
        float[] x = pad(x0, 0, (int) (sr * 0.12f));
        float[] y = x.clone();
        new Biquad("hp", 110, 0.707, 0, sr).run(y);
        int d1 = (int) (sr * 0.0065), d2 = (int) (sr * 0.0118), d3 = (int) (sr * 0.0173);
        float[] er = new float[y.length];
        for (int i = 0; i < y.length; i++) {
            er[i] = (float) ((i >= d1 ? 0.20 * y[i - d1] : 0) + (i >= d2 ? 0.13 * y[i - d2] : 0) + (i >= d3 ? 0.09 * y[i - d3] : 0));
        }
        new Biquad("lp", 3800, 0.707, 0, sr).run(er);
        int d = (int) (sr * 0.0247);
        float[] t = new float[y.length], tail = new float[y.length];
        double lp = 0;
        for (int i = 0; i < y.length; i++) {
            double fb = i >= d ? t[i - d] : 0;
            lp += 0.45 * (fb - lp);
            t[i] = (float) (y[i] + 0.42 * lp);
            tail[i] = t[i] - y[i];
        }
        new Biquad("lp", 3000, 0.707, 0, sr).run(tail);
        float[] out = new float[y.length];
        for (int i = 0; i < y.length; i++) out[i] = y[i] + er[i] + 0.07f * tail[i];
        return level(out, ref);
    }

    private static float[] phone(float[] x0, int sr) {
        double ref = rms(x0);
        int pre = (int) (sr * 0.06f), post = (int) (sr * 0.10f);
        float[] y = pad(x0, pre, post);
        new Biquad("hp", 380, 0.707, 0, sr).run(y);
        new Biquad("hp", 380, 0.707, 0, sr).run(y);
        new Biquad("lp", 3100, 0.707, 0, sr).run(y);
        new Biquad("lp", 3100, 0.707, 0, sr).run(y);
        new Biquad("pk", 1700, 1.1, 5, sr).run(y);
        float peak = 1e-9f; for (float v : y) peak = Math.max(peak, Math.abs(v));
        double k = 2.4, tk = Math.tanh(k), norm = 0.9 / peak;
        for (int i = 0; i < y.length; i++) y[i] = (float) (Math.tanh(k * y[i] * norm) / tk);
        int dd = (int) (sr * 0.0031);
        for (int i = y.length - 1; i >= dd; i--) y[i] += 0.18f * y[i - dd];
        Random rng = new Random(y.length * 31L + 7);
        float[] hiss = new float[y.length];
        for (int i = 0; i < hiss.length; i++) hiss[i] = (float) rng.nextGaussian();
        new Biquad("hp", 900, 0.707, 0, sr).run(hiss);
        new Biquad("lp", 4000, 0.707, 0, sr).run(hiss);
        int keyOn = (int) (pre * 0.4f), keyOff = y.length - (int) (sr * 0.05f), ramp = Math.max(1, sr / 100);
        for (int i = keyOn; i < keyOff; i++) {
            float g = Math.min(1f, Math.min((i - keyOn) / (float) ramp, (keyOff - i) / (float) ramp));
            y[i] += 0.006f * hiss[i] * g;
        }
        int cl = (int) (sr * 0.006f);
        for (int at : new int[]{keyOn, keyOff}) {
            Biquad hp = new Biquad("hp", 1200, 0.707, 0, sr);
            for (int i = 0; i < cl && at + i < y.length; i++) {
                y[at + i] += (float) (hp.step(rng.nextGaussian()) * (1 - i / (double) cl) * 0.12);
            }
        }
        new Biquad("hp", 300, 0.707, 0, sr).run(y);
        return level(y, ref * 0.95);
    }

    private static float[] level(float[] y, double targetRms) {
        double g = targetRms / rms(y);
        float peak = 0;
        for (int i = 0; i < y.length; i++) { y[i] *= g; peak = Math.max(peak, Math.abs(y[i])); }
        if (peak > 0.98f) { float s = 0.98f / peak; for (int i = 0; i < y.length; i++) y[i] *= s; }
        return y;
    }
}
