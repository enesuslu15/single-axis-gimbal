%% MOTOR_TANILAMA  Açık çevrim darbe kayıtlarından motor + redüktör modelini çıkarır
%
% Model (redüktör çıkışında motor açısal hızı wm [°/s], motor komutu u [%]):
%
%       tau * dwm/dt + wm = K * u_eff(t - L)
%
%   Sürtünme (yapışma-kayma / stick-slip):
%       motor duruyorsa (|wm| < 1 °/s) ve |u| < u_s  ->  u_eff = 0      (statik sürtünme, kalkış eşiği)
%       aksi halde                                     ->  u_eff = u - sign(u)*u_c   (kinetik sürtünme)
%   L: elektriksel/haberleşme gecikmesi
%   Dişli boşluğu (backlash) b [°]: platform, motor çıkış milini ancak boşluk kapandıktan sonra izler.
%       Her darbe yön değiştirerek başladığı için (konumlandırma ters yönden yapıldı)
%       darbe başında boşluğun tamamı kapatılmak zorunda.
%   Ölçülen gyro hızı = platform hızı (boşluk içindeyken 0, kavramadayken wm).
%
% Kalkış eşiği u_s, kart üzerinde 'e+'/'e-' komutuyla ölçüldü (+ yön %10,0, - yön %11,1).
% K, tau, u_c, b ve L her yön için ayrı, ölçülen hız eğrisine en küçük kareler uyumuyla bulunur.
% Not (29.11.2026): redüktör elle geri döndürülebiliyor; boşluk elle ölçülemedi, darbelerden çıkarıldı.
%
% Çıktı: motor_parametreleri.mat  ve  sekiller/motor_tanilama.png
%
% Not: motor komutu işareti: kartta motor(+) açıyı AZALTIR. Burada u, açıyı ARTIRAN yönde pozitif
%      alınır (u = -motor), böylece model "u>0 -> w>0" olur.

kok = fileparts(mfilename('fullpath'));
veri = fullfile(kok, '..', 'veri');
dosyalar = struct('ad', {'tanilama_artiyon', 'tanilama_eksiyon'}, 'us', {11.1, 10.0});
%  açı artıran yön = motor(-) -> kalkış eşiği %11,1 ;  azaltan yön = motor(+) -> %10,0

Ts = 0.01;   % kayıt 100 Hz
sonuc = struct();
fig = figure('Name', 'Motor tanılama', 'Position', [100 100 1100 650]);
if exist('theme', 'file'), theme(fig, 'light'); end   % rapor için açık tema (R2025)

for k = 1:numel(dosyalar)
    f = dir(fullfile(veri, ['*_' dosyalar(k).ad '.csv']));
    assert(~isempty(f), 'Kayıt bulunamadı: %s', dosyalar(k).ad);
    T = readtable(fullfile(f(end).folder, f(end).name));
    t = (T.ms - T.ms(1)) / 1000;
    u = -double(T.u) / 10;            % %, açıyı artıran yön +
    w = double(T.hiz) / 10;           % °/s
    man = T.durum == 4;               % yalnız MANUEL (açık çevrim) bölümler + sonrasındaki duruş

    % Darbeler: MANUEL bölümün başı ve sonu. Her darbe sıfır hızdan ayrı simüle edilir
    % (kontrollü konumlandırma bölümleri uyuma katılmaz).
    bas = find(diff([0; man]) == 1);
    son = find(diff([man; 0]) == -1);
    darbe = [bas - 3, min(numel(t), son + 15)];      % 30 ms önce .. bitişten 150 ms sonra

    us = dosyalar(k).us;
    yon = sign(mean(u(man)));         % bu kayıttaki darbe yönü

    % Başlangıç tahmini: tepe hızların komuta göre doğrusal uyumu  w_tepe = K*(u - u_c)
    utepe = arrayfun(@(i) abs(mean(u(bas(i):son(i)))), 1:numel(bas))';
    wtepe = arrayfun(@(i) max(abs(w(bas(i):son(i)))), 1:numel(bas))';
    c = polyfit(utepe, wtepe, 1);
    p0 = [c(1), 0.02, max(0.5, -c(2) / c(1)), 0.005, 5];

    % Parametreler: p = [K, tau, u_c, L, b]
    maliyet = @(p) model_hata(p, t, u, w, darbe, us, Ts);
    secenek = optimset('Display', 'off', 'MaxFunEvals', 8000, 'MaxIter', 8000);
    p = fminsearch(maliyet, p0, secenek);
    p = fminsearch(maliyet, p, secenek);     % yeniden başlat (Nelder-Mead yerel takılmaya karşı)
    p(2:5) = abs(p(2:5));
    [hata, wm, pencere] = model_hata(p, t, u, w, darbe, us, Ts);
    r2 = 1 - sum((w(pencere) - wm(pencere)).^2) / sum((w(pencere) - mean(w(pencere))).^2);

    alan = ternary(yon > 0, 'arti', 'eksi');
    sonuc.(alan) = struct('K', p(1), 'tau', p(2), 'u_c', p(3), 'L', p(4), 'b', p(5), 'u_s', us, ...
                          'RMS', sqrt(hata), 'R2', r2, 'dosya', f(end).name);
    fprintf('%s yön: K = %.2f (°/s)/%%, tau = %.1f ms, u_c = %.2f %%, L = %.0f ms, boşluk b = %.1f°, u_s = %.1f %%   (RMS %.1f °/s, R² = %.3f)\n', ...
            alan, p(1), 1000*p(2), p(3), 1000*p(4), p(5), us, sqrt(hata), r2);

    subplot(2, 1, k);
    wg = nan(size(w)); wg(pencere) = w(pencere);            % yalnız darbe pencereleri
    wmg = nan(size(wm)); wmg(pencere) = wm(pencere);
    plot(t, wg, 'Color', [0.45 0.45 0.45], 'LineWidth', 1); hold on;
    plot(t, wmg, 'r', 'LineWidth', 1.5);
    yyaxis right; ug = nan(size(u)); ug(pencere) = u(pencere); plot(t, ug, 'k:'); ylabel('u (%)'); yyaxis left;
    ylabel('\omega (°/s)'); grid on;
    title(sprintf('%s yön: K=%.2f (°/s)/%%,  \\tau=%.0f ms,  u_c=%.1f%%,  L=%.0f ms,  boşluk=%.1f°,  R^2=%.3f', ...
          alan, p(1), 1000*p(2), p(3), 1000*p(4), p(5), r2), 'Interpreter', 'tex');
    legend('ölçülen (gyro)', 'model', 'motor komutu', 'Location', 'best');
end
xlabel('zaman (s)');

% İki yönün ortalaması (simülasyonda kullanılan tek model)
motor.K   = mean([sonuc.arti.K,   sonuc.eksi.K]);
motor.tau = mean([sonuc.arti.tau, sonuc.eksi.tau]);
motor.u_c = mean([sonuc.arti.u_c, sonuc.eksi.u_c]);
motor.L   = mean([sonuc.arti.L,   sonuc.eksi.L]);
motor.b   = mean([sonuc.arti.b,   sonuc.eksi.b]);
motor.u_s_arti = sonuc.arti.u_s;    % açıyı artıran yön kalkış eşiği
motor.u_s_eksi = sonuc.eksi.u_s;
motor.yonler = sonuc;
fprintf('\nOrtalama model: K = %.2f (°/s)/%%, tau = %.1f ms, u_c = %.2f %%, L = %.0f ms, boşluk = %.1f°\n', ...
        motor.K, 1000*motor.tau, motor.u_c, 1000*motor.L, motor.b);

if ~exist(fullfile(kok, 'sekiller'), 'dir'), mkdir(fullfile(kok, 'sekiller')); end
exportgraphics(gcf, fullfile(kok, 'sekiller', 'motor_tanilama.png'), 'Resolution', 130);
save(fullfile(kok, 'motor_parametreleri.mat'), 'motor');
fprintf('Kaydedildi: motor_parametreleri.mat, sekiller/motor_tanilama.png\n');

%% ---------------------------------------------------------------- yerel fonksiyonlar
function [J, wm, pencere] = model_hata(p, t, u, w, darbe, us, Ts)
    % Her darbeyi sıfır hızdan başlatıp ayrı simüle eder; hata yalnız darbe pencerelerinde.
    K = p(1); tau = max(abs(p(2)), 1e-3); uc = abs(p(3)); L = abs(p(4));
    b = abs(p(5));
    n = numel(t);
    wm = zeros(n, 1);                  % model PLATFORM hızı (gyro ile karşılaştırılan)
    pencere = false(n, 1);
    gecikme = L / Ts;
    alt = 10;                          % 100 Hz örnek içinde 10 alt adım (1 ms), Euler
    h = Ts / alt;
    for d = 1:size(darbe, 1)
        x = 0;                         % motor çıkış hızı
        ud = sign(mean(u(darbe(d,1)+3 : max(darbe(d,1)+3, darbe(d,2)-15))));   % darbe yönü
        bosluk = -ud * b / 2;          % motor - platform konum farkı: darbe başında ters uçta
        for i = darbe(d, 1) + 1 : darbe(d, 2)
            pencere(i) = true;
            wp_top = 0;
            for s = 1:alt
                tg = (i - 2) + s / alt - gecikme;          % gecikmeli zaman (örnek cinsinden)
                ui = u(max(darbe(d, 1), min(n, floor(tg) + 1)));
                if abs(x) < 1 && abs(ui) < us
                    x = 0;                                 % yapışık (statik sürtünme)
                else
                    if ui ~= 0
                        ueff = ui - sign(ui) * uc;         % kinetik sürtünme
                    else
                        ueff = -sign(x) * uc;              % komut kesildi: sürtünme frenler
                    end
                    xn = x + h * (K * ueff - x) / tau;
                    if ui == 0 && sign(xn) ~= sign(x), xn = 0; end
                    x = xn;
                end
                % Boşluk: fark [-b/2, +b/2] aralığında platform durur; kenara dayanınca motorla gider
                yeni = bosluk + h * x;
                if abs(yeni) <= b / 2
                    bosluk = yeni; wp = 0;
                else
                    bosluk = sign(yeni) * b / 2; wp = x;
                end
                wp_top = wp_top + wp;
            end
            wm(i) = wp_top / alt;
        end
    end
    e = w(pencere) - wm(pencere);
    J = mean(e .^ 2);
end

function c = ternary(k, a, b)
    if k, c = a; else, c = b; end
end
