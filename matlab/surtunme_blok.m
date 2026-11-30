function ueff = surtunme(u, wm, mdl)
% Yapışma-kayma (stick-slip) sürtünmesi, motor_tanilama.m ile aynı model.
%  u  : motor komutu [%] (u > 0 açıyı artırır)
%  wm : motor çıkış hızı [°/s]
%  Duruyorsa ve |u| kalkış eşiğinin altındaysa motor kalkmaz; hareket halindeyken kinetik sürtünme düşülür.
%#codegen
if u >= 0
    us = mdl.u_s_arti;
else
    us = mdl.u_s_eksi;
end
if abs(wm) < 1 && abs(u) < us
    ueff = -wm / max(mdl.K, 1e-6);        % yapışık: hızı hızla sıfıra çek
elseif u ~= 0
    ueff = u - sign(u) * mdl.u_c;
else
    ueff = -sign(wm) * mdl.u_c;           % komut yok: sürtünme frenler
end
end
