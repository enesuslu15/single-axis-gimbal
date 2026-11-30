%% GIMBAL_MODEL_OLUSTUR  gimbal_model.slx Simulink modelini programla kurar
%
% Model yapısı:
%
%  ref ──►┌────────────┐ u(%) ┌─────────┐  ┌──────────┐  ┌─────────┐ wm ┌───┐ θm ┌─────────┐ θrel   θabs
%         │ Kontrolcü  ├─────►│ Gecikme ├─►│Sürtünme  ├─►│ K/(τs+1)├───►│ ∫ ├───►│ Boşluk  ├──►(+)──┬──►
%  ┌─────►│ (control.c │      │   L     │  │stick-slip│  └─────────┘    └───┘    │ b       │   ▲    │
%  │  ┌──►│  ile aynı) │      └─────────┘  └──────────┘       ▲ wm               └─────────┘   │θtaban
%  │  │   └────────────┘                         └─────────────┘                                │
%  │  │  aci (MPU, 1/(Tf s+1))  ◄───────────────────────────────────────────────────────────────┤
%  │  └─ hiz (gyro, s/(Tf s+1)) ◄──────────────────────────────────────────────────────────────┘
%
%  - Kontrolcü: ayrık (Ts = 1 ms) MATLAB Function bloğu, kartın C kodunun birebir karşılığı.
%  - θtaban: taban (tahta) eğimi, bozucu girişi. Deney kaydından ya da sentetik.
%  - Platform tabana göre θrel döner; MPU yere göre θabs = θrel + θtaban ölçer.
%
% Çalıştırma: gimbal_parametreler; gimbal_model_olustur;

kok = fileparts(mfilename('fullpath'));
m = 'gimbal_model';
if bdIsLoaded(m), close_system(m, 0); end
if exist(fullfile(kok, [m '.slx']), 'file'), delete(fullfile(kok, [m '.slx'])); end
new_system(m);

lib.fw   = 'simulink/Sources/From Workspace';
lib.mf   = 'simulink/User-Defined Functions/MATLAB Function';
lib.td   = 'simulink/Continuous/Transport Delay';
lib.tf   = 'simulink/Continuous/Transfer Fcn';
lib.int  = 'simulink/Continuous/Integrator';
lib.bl   = 'simulink/Discontinuities/Backlash';
lib.sum  = 'simulink/Math Operations/Sum';
lib.tw   = 'simulink/Sinks/To Workspace';
lib.sc   = 'simulink/Sinks/Scope';

% ---- Kaynaklar
add_block(lib.fw, [m '/Referans'],   'VariableName', 'ref_ts',   'Position', [30 60 110 90]);
add_block(lib.fw, [m '/Taban egimi'], 'VariableName', 'taban_ts', 'Position', [760 250 840 280]);

% ---- Kontrolcü
add_block(lib.mf, [m '/Kontrolcu'], 'Position', [190 50 320 160]);
% ---- Motor ve mekanik
add_block(lib.td,  [m '/Gecikme L'],  'DelayTime', 'max(mdl.L,1e-4)', 'Position', [360 90 410 120]);
add_block(lib.mf,  [m '/Surtunme'],   'Position', [440 80 540 140]);
add_block(lib.tf,  [m '/Motor'],      'Numerator', '[mdl.K]', 'Denominator', '[mdl.tau 1]', 'Position', [570 90 640 120]);
add_block(lib.int, [m '/Integrator'], 'InitialCondition', 'mdl.th0', 'Position', [670 90 700 120]);
add_block(lib.bl,  [m '/Bosluk'],     'BacklashWidth', 'mdl.b', 'InitialOutput', 'mdl.th0', 'Position', [730 90 790 120]);
add_block(lib.sum, [m '/Topla'],      'Inputs', '++', 'Position', [860 95 880 115]);
% ---- Sensörler
add_block(lib.tf,  [m '/MPU aci'],  'Numerator', '[1]',   'Denominator', '[Tf 1]', 'Position', [860 180 930 210]);
add_block(lib.tf,  [m '/Gyro hiz'], 'Numerator', '[1 0]', 'Denominator', '[Tf 1]', 'Position', [860 330 930 360]);
% ---- Kayıt
add_block(lib.tw, [m '/kayit_aci'],  'VariableName', 'sim_aci',  'SaveFormat', 'Timeseries', 'Position', [1000 180 1070 210]);
add_block(lib.tw, [m '/kayit_hiz'],  'VariableName', 'sim_hiz',  'SaveFormat', 'Timeseries', 'Position', [1000 330 1070 360]);
add_block(lib.tw, [m '/kayit_u'],    'VariableName', 'sim_u',    'SaveFormat', 'Timeseries', 'Position', [360 20 430 50]);
add_block(lib.tw, [m '/kayit_rel'],  'VariableName', 'sim_rel',  'SaveFormat', 'Timeseries', 'Position', [820 30 890 60]);
add_block(lib.tw, [m '/kayit_wref'], 'VariableName', 'sim_wref', 'SaveFormat', 'Timeseries', 'Position', [360 170 430 200]);
add_block(lib.sc, [m '/Gozlem'], 'NumInputPorts', '3', 'Position', [1000 60 1040 140]);

% ---- MATLAB Function kodları
rt = sfroot;
kod_kontrol = fileread(fullfile(kok, 'kontrolcu_blok.m'));
ch = rt.find('-isa', 'Stateflow.EMChart', 'Path', [m '/Kontrolcu']);
ch.Script = kod_kontrol;
ch.ChartUpdate = 'DISCRETE';
ch.SampleTime = 'Ts';
d = ch.find('-isa', 'Stateflow.Data', 'Name', 'P');
d.Scope = 'Parameter';

kod_surt = fileread(fullfile(kok, 'surtunme_blok.m'));
ch2 = rt.find('-isa', 'Stateflow.EMChart', 'Path', [m '/Surtunme']);
ch2.Script = kod_surt;
d2 = ch2.find('-isa', 'Stateflow.Data', 'Name', 'mdl');
d2.Scope = 'Parameter';

% ---- Bağlantılar
L = @(a, b) add_line(m, a, b, 'autorouting', 'smart');
L('Referans/1',   'Kontrolcu/1');
L('MPU aci/1',    'Kontrolcu/2');
L('Gyro hiz/1',   'Kontrolcu/3');
L('Kontrolcu/1',  'Gecikme L/1');
L('Kontrolcu/1',  'kayit_u/1');
L('Kontrolcu/2',  'kayit_wref/1');
L('Gecikme L/1',  'Surtunme/1');
L('Motor/1',      'Surtunme/2');
L('Surtunme/1',   'Motor/1');
L('Motor/1',      'Integrator/1');
L('Integrator/1', 'Bosluk/1');
L('Bosluk/1',     'Topla/1');
L('Bosluk/1',     'kayit_rel/1');
L('Taban egimi/1','Topla/2');
L('Topla/1',      'MPU aci/1');
L('Topla/1',      'Gyro hiz/1');
L('MPU aci/1',    'kayit_aci/1');
L('Gyro hiz/1',   'kayit_hiz/1');
L('Referans/1',   'Gozlem/1');
L('MPU aci/1',    'Gozlem/2');
L('Kontrolcu/1',  'Gozlem/3');

% ---- Çözücü: sabit adımlı (kontrolcü 1 ms, mekanik 0,1 ms)
set_param(m, 'Solver', 'ode4', 'FixedStep', '1e-4', 'StopTime', '10', ...
    'SaveOutput', 'off', 'SaveTime', 'off', 'ReturnWorkspaceOutputs', 'on');
save_system(m, fullfile(kok, [m '.slx']));
fprintf('Model kaydedildi: %s\n', fullfile(kok, [m '.slx']));
