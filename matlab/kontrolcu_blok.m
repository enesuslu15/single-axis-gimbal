function [u, wref] = kontrol(ref, aci, hiz, P)
% Kartın kontrol algoritmasının (Core/Src/control.c, ST_CALIS) birebir karşılığı.
%  Girdi : ref, aci [°], hiz [°/s]  -  Çıktı: u [%] (u > 0 açıyı artırır), wref [°/s]
%  P.mod = 0 tekli PID (P / PD / PID için ki, kd sıfırlanır), 1 kaskad
%#codegen
persistent integ
if isempty(integ), integ = 0; end
dt = 1e-3;

e = ref - aci;
wref = 0;

if P.mod == 1
    % ---------------- KASKAD
    if abs(e) < P.db
        integ = 0;                  % hedefte: motor dur, iç integral sıfır
        u = 0;
        return;
    end
    wref = min(max(P.kpo * e, -P.wmax), P.wmax);
    ew = wref - hiz;
    p = P.kpi * ew;
    once = p + integ;
    if ~((once > P.umax && ew > 0) || (once < -P.umax && ew < 0))
        integ = integ + P.kii * ew * dt;          % koşullu integrasyon
    end
    integ = min(max(integ, -P.umax), P.umax);
    m = motor_komutu(p + integ, P);
else
    % ---------------- TEKLİ PID
    olu = abs(e) < P.db;
    if olu, e = 0; end
    p = P.kp * e;
    d = -P.kd * hiz;                               % ölçüm üzerinden türev
    once = p + integ + d;
    uzak = abs(e) > P.isep;                        % integral ayırma
    if ~olu && ~uzak && ~((once > P.umax && e > 0) || (once < -P.umax && e < 0))
        integ = integ + P.ki * e * dt;
    end
    integ = min(max(integ, -P.umax), P.umax);
    m = motor_komutu(p + integ + d, P);
end
u = -m / 10;                                       % kartta motor(+) açıyı azaltır; ‰ -> %
end

function m = motor_komutu(out, P)
% control.c motor_komutu(): işaret çevirme, deadband kompanzasyonu, doyum
m = -out;
if m > 2
    m = m + P.dp;
elseif m < -2
    m = m - P.dn;
else
    m = 0;
end
m = min(max(m, -P.umax), P.umax);
end
