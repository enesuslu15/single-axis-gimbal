%% GIMBAL_PARAMETRELER  Simulink modelinin kullandığı tüm değerler
%
% Çalışma alanına şunları yazar:
%   mdl  : motor + redüktör + boşluk modeli (motor_tanilama.m çıktısından)
%   P    : kontrolcü parametreleri (kartın varsayılanlarıyla aynı, control.c)
%   Ts   : kontrolcü örnekleme periyodu (1 kHz)
%   Tf   : sensör alçak geçiren filtre zaman sabiti (MPU DLPF ~42 Hz)
%
% İşaret kuralı (modelde): u > 0 açıyı ARTIRIR.  Kartta motor(+) açıyı azaltır, yani u = -motor.

kok = fileparts(mfilename('fullpath'));

%% Tanılanan motor modeli
mp = fullfile(kok, 'motor_parametreleri.mat');
if exist(mp, 'file')
    S = load(mp);
    mdl = S.motor;
else
    warning('motor_parametreleri.mat yok, motor_tanilama.m çalıştırın. Varsayılanlar kullanılıyor.');
    mdl = struct('K', 6.1, 'tau', 0.040, 'u_c', 3.2, 'L', 0.006, 'b', 9.8, 'u_s_arti', 11.1, 'u_s_eksi', 10.0);
end
% Simulink modeli tek (ortalama) motor kullanır; yönlere göre farklar mdl_yonler içinde.
% MATLAB Function bloklarına yalnız sayısal alanlı yapı verilebilir: metin/alt yapıları ayır.
if isfield(mdl, 'yonler'), mdl_yonler = mdl.yonler; mdl = rmfield(mdl, 'yonler'); end
mdl.th0 = 0;            % başlangıç platform açısı (tabana göre), senaryoda değiştirilir

%% Sensör
Tf = 1 / (2 * pi * 42);  % MPU DLPF ~42 Hz -> ~3,8 ms
Ts = 1e-3;               % kontrol döngüsü 1 kHz (TIM2)

%% Kontrolcü (Core/Src/control.c varsayılanları, 29.11.2026)
%  Birimler kartla aynı: kazançlar binde (‰) cinsinden motor komutu üretir.
P.mod  = 1;        % 0 = tekli PID, 1 = kaskad
P.kp   = 6.0;      % ‰ / °
P.ki   = 10.0;     % ‰ / (°·s)
P.kd   = 0.5;      % ‰ / (°/s)
P.db   = 0.3;      % ° hata ölü bandı
P.isep = 2.0;      % ° integral ayırma
P.kpo  = 8.0;      % kaskad dış: (°/s)/°
P.wmax = 80.0;     % °/s
P.kpi  = 2.0;      % kaskad iç: ‰/(°/s)
P.kii  = 10.0;     % ‰/°
P.dp   = 85;       % ‰ motor(+) (açı azaltan) kalkış desteği
P.dn   = 95;       % ‰ motor(-) (açı artıran) kalkış desteği
P.umax = 400;      % ‰ motor komut sınırı
