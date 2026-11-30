%% SIMULASYONLAR  Gimbal modeli: deneyle doğrulama + kontrolcü karşılaştırmaları
%
% Gerekenler: motor_tanilama.m bir kez çalıştırılmış olmalı (motor_parametreleri.mat).
% Çıktılar:   sekiller/*.png  ve  sonuclar.md (tablolar)
%
%  1) Doğrulama: kartta yapılmış deneylerin (veri/*.csv) referansı ve ölçülen taban hareketi modele verilir,
%     simülasyon ile ölçüm aynı grafikte karşılaştırılır.
%  2) Kontrolcü karşılaştırması (yalnız simülasyon): P, PD, PID (tekli) ve kaskad;
%     10° basamak cevabı ve sinüs taban bozucusu.
%  3) Dişli boşluğunun etkisi: aynı kaskad kontrolcü, b = ölçülen ve b = 0.

kok = fileparts(mfilename('fullpath'));
veri = fullfile(kok, '..', 'veri');
sek = fullfile(kok, 'sekiller');
if ~exist(sek, 'dir'), mkdir(sek); end

gimbal_parametreler;                       % mdl, P, Ts, Tf
model = 'gimbal_model';
if ~exist(fullfile(kok, [model '.slx']), 'file'), gimbal_model_olustur; end
load_system(fullfile(kok, [model '.slx']));
rapor = strings(0);
rapor(end+1) = "# Simülasyon Sonuçları";
rapor(end+1) = "";
rapor(end+1) = sprintf("Oluşturulma: %s  (simulasyonlar.m)", string(datetime('now', 'Format', 'dd.MM.yyyy HH:mm')));
rapor(end+1) = "";
rapor(end+1) = sprintf("Motor modeli: K = %.2f (°/s)/%%, τ = %.0f ms, u_c = %.1f %%, L = %.0f ms, boşluk b = %.1f°, kalkış eşiği +%.1f / −%.1f %%", ...
    mdl.K, 1000*mdl.tau, mdl.u_c, 1000*mdl.L, mdl.b, mdl.u_s_arti, mdl.u_s_eksi);
rapor(end+1) = "";

%% ===================== 1) DOĞRULAMA: BASAMAK
deneyler = { 'tekli_basamak10', 0, 'Tekli PID';  'kaskad2_kpi2_kii10', 1, 'Kaskad PID' };
fig = yeni_sekil('Doğrulama - basamak', [100 100 1100 650]);
rapor(end+1) = "## 1. Model doğrulama — 10° basamak (deney ve simülasyon)";
rapor(end+1) = "";
rapor(end+1) = "| Kontrolcü | | Yükselme (ms) | Aşım (%) | Yerleşme %5 (ms) | Son değer (°) |";
rapor(end+1) = "|---|---|---|---|---|---|";
for k = 1:size(deneyler, 1)
    D = deney_oku(veri, deneyler{k, 1});
    Pk = P; Pk.mod = deneyler{k, 2};
    mk = mdl; mk.th0 = D.aci(1);
    S = sim_calistir(model, Pk, mk, D.t, D.ref, D.t, zeros(size(D.t)), D.t(end), Ts, Tf);
    subplot(2, 1, k);
    plot(D.t, D.ref, 'k--', D.t, D.aci, 'Color', [0.2 0.4 0.8], 'LineWidth', 1.4); hold on;
    plot(S.t, S.aci, 'r', 'LineWidth', 1.2);
    grid on; ylabel('açı (°)'); title(deneyler{k, 3});
    legend('referans', 'deney (MPU)', 'simülasyon', 'Location', 'southeast');
    ed = basamak_olcut(D.t, D.aci, D.ref); es = basamak_olcut(S.t, S.aci, interp1(D.t, D.ref, S.t, 'previous', 'extrap'));
    for j = 1:min(numel(ed), numel(es))
        rapor(end+1) = sprintf("| %s | deney %+.0f→%+.0f° | %.0f | %.1f | %.0f | %.2f |", deneyler{k,3}, ed(j).y0, ed(j).r, 1000*ed(j).yuk, ed(j).asim, 1000*ed(j).yer, ed(j).son); %#ok<*SAGROW>
        rapor(end+1) = sprintf("| | simülasyon | %.0f | %.1f | %.0f | %.2f |", 1000*es(j).yuk, es(j).asim, 1000*es(j).yer, es(j).son);
    end
end
xlabel('zaman (s)');
kaydet(fig, sek, 'dogrulama_basamak');
rapor(end+1) = "";

%% ===================== 1b) DOĞRULAMA: BOZUCU (gerçek taban hareketi modele verilir)
deneyler = { 'tekli_bozucu', 0, 'Tekli PID';  'kaskad_bozucu', 1, 'Kaskad PID' };
fig = yeni_sekil('Doğrulama - bozucu', [100 100 1100 700]);
rapor(end+1) = "## 2. Model doğrulama — taban elle sallanırken (ölçülen taban hareketi simülasyona verildi)";
rapor(end+1) = "";
rapor(end+1) = "| Kontrolcü | | Platform sapması RMS (°) | En büyük sapma (°) | ±1° içinde (%) |";
rapor(end+1) = "|---|---|---|---|---|";
for k = 1:size(deneyler, 1)
    D = deney_oku(veri, deneyler{k, 1});
    taban = (D.aci - D.pot) - (D.aci(1) - D.pot(1));          % taban eğiminin değişimi
    Pk = P; Pk.mod = deneyler{k, 2};
    mk = mdl; mk.th0 = D.aci(1);
    S = sim_calistir(model, Pk, mk, D.t, D.ref, D.t, taban, D.t(end), Ts, Tf);
    subplot(2, 1, k);
    plot(D.t, taban, 'Color', [0.7 0.7 0.7]); hold on;
    plot(D.t, D.aci, 'Color', [0.2 0.4 0.8], 'LineWidth', 1.3);
    plot(S.t, S.aci, 'r', 'LineWidth', 1.1);
    grid on; ylabel('açı (°)'); title(deneyler{k, 3});
    legend('taban eğimi (bozucu)', 'platform - deney', 'platform - simülasyon', 'Location', 'best');
    [rd, md, id] = sapma(D.aci - D.ref);
    [rs, ms, is] = sapma(S.aci - interp1(D.t, D.ref, S.t, 'previous', 'extrap'));
    rapor(end+1) = sprintf("| %s | deney | %.2f | %.2f | %.0f |", deneyler{k,3}, rd, md, id);
    rapor(end+1) = sprintf("| | simülasyon | %.2f | %.2f | %.0f |", rs, ms, is);
end
xlabel('zaman (s)');
kaydet(fig, sek, 'dogrulama_bozucu');
rapor(end+1) = "";

%% ===================== 2) KONTROLCÜ KARŞILAŞTIRMASI
yap = struct('ad', {'P', 'PD', 'PID', 'Kaskad'}, ...
             'mod', {0, 0, 0, 1}, 'ki', {0, 0, P.ki, P.ki}, 'kd', {0, P.kd, P.kd, P.kd});
T = 4; t = (0:Ts:T)';
ref = 10 * (t >= 0.5);
fig = yeni_sekil('Karşılaştırma - basamak', [100 100 1000 450]);
rapor(end+1) = "## 3. Kontrolcü karşılaştırması (simülasyon) — 10° basamak";
rapor(end+1) = "";
rapor(end+1) = "| Yapı | Yükselme (ms) | Aşım (%) | Yerleşme %5 (ms) | Kalıcı hata (°) |";
rapor(end+1) = "|---|---|---|---|---|";
for k = 1:numel(yap)
    Pk = P; Pk.mod = yap(k).mod; Pk.ki = yap(k).ki; Pk.kd = yap(k).kd;
    S = sim_calistir(model, Pk, mdl, t, ref, t, 0*t, T, Ts, Tf);
    plot(S.t, S.aci, 'LineWidth', 1.4); hold on;
    o = basamak_olcut(S.t, S.aci, interp1(t, ref, S.t, 'previous'));
    rapor(end+1) = sprintf("| %s | %.0f | %.1f | %.0f | %+.2f |", yap(k).ad, 1000*o(1).yuk, o(1).asim, 1000*o(1).yer, 10 - o(1).son);
end
plot(t, ref, 'k--'); grid on; xlabel('zaman (s)'); ylabel('açı (°)');
legend([{yap.ad}, {'referans'}], 'Location', 'southeast');
title('10° basamak: P, PD, PID ve kaskad (simülasyon, ölçülen motor + 9,8° boşluk modeli)');
kaydet(fig, sek, 'karsilastirma_basamak');
rapor(end+1) = "";

% --- Sinüs taban bozucusu
frekans = [0.5 1.0];   % Hz
genlik = 10;           % °
T = 6; t = (0:Ts:T)';
fig = yeni_sekil('Karşılaştırma - bozucu', [100 100 1100 650]);
rapor(end+1) = sprintf("## 4. Kontrolcü karşılaştırması (simülasyon) — taban ±%d° sinüs, ref = 0", genlik);
rapor(end+1) = "";
rapor(end+1) = "| Yapı | Frekans (Hz) | Platform RMS (°) | En büyük (°) | Bastırma oranı (taban RMS / platform RMS) |";
rapor(end+1) = "|---|---|---|---|---|";
for f = 1:numel(frekans)
    taban = genlik * sin(2 * pi * frekans(f) * t);
    subplot(numel(frekans), 1, f);
    plot(t, taban, 'Color', [0.75 0.75 0.75]); hold on;
    for k = 1:numel(yap)
        Pk = P; Pk.mod = yap(k).mod; Pk.ki = yap(k).ki; Pk.kd = yap(k).kd;
        S = sim_calistir(model, Pk, mdl, t, 0*t, t, taban, T, Ts, Tf);
        plot(S.t, S.aci, 'LineWidth', 1.2);
        sabit = S.t > 1;                                  % ilk saniye geçici
        [r, mx] = sapma(S.aci(sabit));
        rapor(end+1) = sprintf("| %s | %.1f | %.2f | %.2f | %.1f |", yap(k).ad, frekans(f), r, mx, (genlik/sqrt(2)) / r);
    end
    grid on; ylabel('açı (°)'); title(sprintf('taban ±%d° , %.1f Hz', genlik, frekans(f)));
    legend([{'taban'}, {yap.ad}], 'Location', 'eastoutside');
end
xlabel('zaman (s)');
kaydet(fig, sek, 'karsilastirma_bozucu');
rapor(end+1) = "";

%% ===================== 3) DİŞLİ BOŞLUĞUNUN ETKİSİ
fig = yeni_sekil('Boşluk etkisi', [100 100 1000 650]);
rapor(end+1) = "## 5. Dişli boşluğunun etkisi (kaskad, simülasyon)";
rapor(end+1) = "";
rapor(end+1) = "| Boşluk (°) | 10° basamak aşım (%) | Yerleşme (ms) | 1 Hz ±10° taban: platform RMS (°) | En büyük (°) |";
rapor(end+1) = "|---|---|---|---|---|";
bler = [mdl.b, mdl.b/2, 0];
t1 = (0:Ts:4)'; ref1 = 10 * (t1 >= 0.5);
t2 = (0:Ts:6)'; tab2 = 10 * sin(2*pi*1*t2);
for k = 1:numel(bler)
    mk = mdl; mk.b = max(bler(k), 1e-3);
    S1 = sim_calistir(model, P, mk, t1, ref1, t1, 0*t1, 4, Ts, Tf);
    S2 = sim_calistir(model, P, mk, t2, 0*t2, t2, tab2, 6, Ts, Tf);
    subplot(2,1,1); plot(S1.t, S1.aci, 'LineWidth', 1.3); hold on;
    subplot(2,1,2); plot(S2.t, S2.aci, 'LineWidth', 1.2); hold on;
    o = basamak_olcut(S1.t, S1.aci, interp1(t1, ref1, S1.t, 'previous'));
    [r, mx] = sapma(S2.aci(S2.t > 1));
    rapor(end+1) = sprintf("| %.1f | %.1f | %.0f | %.2f | %.2f |", bler(k), o(1).asim, 1000*o(1).yer, r, mx);
end
etiket = arrayfun(@(b) sprintf('boşluk %.1f°', b), bler, 'UniformOutput', false);
subplot(2,1,1); plot(t1, ref1, 'k--'); grid on; ylabel('açı (°)'); title('10° basamak'); legend([etiket, {'referans'}], 'Location', 'southeast');
subplot(2,1,2); grid on; ylabel('açı (°)'); xlabel('zaman (s)'); title('taban ±10°, 1 Hz'); legend(etiket, 'Location', 'eastoutside');
kaydet(fig, sek, 'bosluk_etkisi');
rapor(end+1) = "";
rapor(end+1) = "Şekiller: `matlab/sekiller/`";

writelines(rapor, fullfile(kok, 'sonuclar.md'));
fprintf('%s\n', rapor);
close_system(model, 0);

%% ================================================================ yardımcılar
function D = deney_oku(veri, ad)
    f = dir(fullfile(veri, ['*_' ad '.csv']));
    assert(~isempty(f), 'Kayıt yok: %s', ad);
    T = readtable(fullfile(f(end).folder, f(end).name));
    D.t = (T.ms - T.ms(1)) / 1000;
    D.ref = T.ref / 10; D.aci = T.aci / 10; D.pot = T.pot / 10; D.hiz = T.hiz / 10; D.u = -T.u / 10;
    % Yalnız kontrolün çalıştığı (durum 2) kısım
    i = find(T.durum == 2, 1, 'first');
    j = find(T.durum == 2, 1, 'last');
    for alan = ["t", "ref", "aci", "pot", "hiz", "u"]
        D.(alan) = D.(alan)(i:j);
    end
    D.t = D.t - D.t(1);
end

function S = sim_calistir(model, P, mdl, tr, ref, tt, taban, T, Ts, Tf)
    in = Simulink.SimulationInput(model);
    in = in.setVariable('P', P).setVariable('mdl', mdl).setVariable('Ts', Ts).setVariable('Tf', Tf);
    in = in.setVariable('ref_ts', timeseries(ref(:), tr(:)));
    in = in.setVariable('taban_ts', timeseries(taban(:), tt(:)));
    in = in.setModelParameter('StopTime', num2str(T));
    out = sim(in);
    tt = (0:1e-3:T)';                       % 1 kHz'e yeniden örnekle
    S.t = tt;
    S.aci = interp1(out.sim_aci.Time, squeeze(out.sim_aci.Data), tt);
    S.hiz = interp1(out.sim_hiz.Time, squeeze(out.sim_hiz.Data), tt);
    S.u   = interp1(out.sim_u.Time,   squeeze(out.sim_u.Data),   tt, 'previous', 'extrap');
end

function o = basamak_olcut(t, y, r)
    % ref'in her değiştiği an bir basamak: yükselme %10-90, aşım, %5 yerleşme, son değer
    k = [find(abs(diff(r)) > 0.1) + 1; numel(t) + 1];
    o = struct('y0', {}, 'r', {}, 'yuk', {}, 'asim', {}, 'yer', {}, 'son', {});
    for i = 1:numel(k) - 1
        a = k(i); b = k(i + 1) - 1;
        tt = t(a:b) - t(a); yy = y(a:b); y0 = yy(1); rr = r(a); adim = rr - y0;
        if abs(adim) < 0.5, continue; end
        n = (yy - y0) / adim;
        i10 = find(n >= 0.1, 1); i90 = find(n >= 0.9, 1);
        yuk = NaN; if ~isempty(i10) && ~isempty(i90), yuk = tt(i90) - tt(i10); end
        dis = find(abs(yy - rr) > 0.05 * abs(adim), 1, 'last');
        if isempty(dis), yer = 0; elseif dis < numel(tt), yer = tt(dis + 1); else, yer = NaN; end
        son = mean(yy(max(1, end - round(numel(yy) / 10)):end));
        o(end + 1) = struct('y0', y0, 'r', rr, 'yuk', yuk, 'asim', max(0, (max(n) - 1) * 100), 'yer', yer, 'son', son);
    end
end

function [r, mx, ic] = sapma(e)
    r = sqrt(mean(e .^ 2)); mx = max(abs(e)); ic = 100 * mean(abs(e) < 1);
end

function fig = yeni_sekil(ad, konum)
    fig = figure('Name', ad, 'Position', konum, 'Visible', 'off');
    if exist('theme', 'file'), theme(fig, 'light'); end
end

function kaydet(fig, sek, ad)
    exportgraphics(fig, fullfile(sek, [ad '.png']), 'Resolution', 130);
    close(fig);
end
