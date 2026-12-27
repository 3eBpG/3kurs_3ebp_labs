%% ЛР № 9 — Вариант 9 (объект из ЛР № 3 и № 6)
% Запуск: нажми Run (F5) в MATLAB — построит все 6 графиков +-20% и выведет таблицы!

clear; clc; close all;

% Исходный объект Wo(p) = 1.5 / (p^3 + 2.5p^2 + 0.5p - 1)
Wo = tf(1.5, [1 2.5 0.5 -1]);

% Вспомогательная функция для ПИД-регулятора (работает в любой версии MATLAB)
make_cl = @(Kp, Ki, Kd) feedback(tf([Kd Kp Ki], [1 0]) * Wo, 1);

% Настройки двух регуляторов: {Название, Kp, Ki, Kd, t_end}
regs = {
    'Биномиальная форма', 1.3177, 0.1017, 1.2292, 35;
    'Фильтр Баттерворта', 2.2076, 0.5699, 1.7623, 25;
};

param_names = {'K_П', 'K_И', 'K_Д'};
fig_num = 1;

for r = 1:size(regs, 1)
    reg_name = regs{r, 1};
    base = [regs{r, 2}, regs{r, 3}, regs{r, 4}];
    t_end = regs{r, 5};
    
    fprintf('\n================ %s ================\n', reg_name);
    W_base = make_cl(base(1), base(2), base(3));
    info0 = stepinfo(W_base, 'SettlingTimeThreshold', 0.05);
    fprintf('Расчётный   : y_max = %.3f | sigma = %.2f%% | t_п = %.2f с\n', ...
            info0.Peak, info0.Overshoot, info0.SettlingTime);
    
    for p = 1:3
        v_minus = base; v_minus(p) = base(p) * 0.8; % -20%
        v_plus  = base; v_plus(p)  = base(p) * 1.2; % +20%
        
        W_minus = make_cl(v_minus(1), v_minus(2), v_minus(3));
        W_plus  = make_cl(v_plus(1),  v_plus(2),  v_plus(3));
        
        im = stepinfo(W_minus, 'SettlingTimeThreshold', 0.05);
        ip = stepinfo(W_plus,  'SettlingTimeThreshold', 0.05);
        
        fprintf('%s -20%% (%.3f): y_max = %.3f | sigma = %.2f%% | t_п = %.2f с\n', ...
                param_names{p}, v_minus(p), im.Peak, im.Overshoot, im.SettlingTime);
        fprintf('%s +20%% (%.3f): y_max = %.3f | sigma = %.2f%% | t_п = %.2f с\n', ...
                param_names{p}, v_plus(p),  ip.Peak, ip.Overshoot, ip.SettlingTime);
        
        figure(fig_num); fig_num = fig_num + 1;
        step(W_base, W_minus, W_plus, t_end);
        grid on;
        legend('1. Расчётный', ...
               sprintf('2. %s -20%% (%.3f)', param_names{p}, v_minus(p)), ...
               sprintf('3. %s +20%% (%.3f)', param_names{p}, v_plus(p)), ...
               'Location', 'northeast');
        title(sprintf('%s: влияние %s (±20%%)', reg_name, param_names{p}));
        xlabel('Время t, с'); ylabel('y(t)');
    end
end

% Общий график сравнения: исходная vs Биномиальная vs Баттерворт
W_orig = feedback(Wo, 1);
W_bin  = make_cl(regs{1,2}, regs{1,3}, regs{1,4});
W_but  = make_cl(regs{2,2}, regs{2,3}, regs{2,4});

figure(fig_num); fig_num = fig_num + 1;
step(W_orig, W_bin, W_but, 55); grid on;
legend('Исходная (без ПИД)', 'ПИД (Биномиальная)', 'ПИД (Баттерворт)');
title('Сравнение переходных характеристик (Вариант 9)');
xlabel('Время t, с'); ylabel('y(t)');

% ЛАЧХ разомкнутых систем с ПИД-регуляторами (для отчёта)
figure(fig_num);
bode(Wo, tf([regs{1,4} regs{1,2} regs{1,3}], [1 0])*Wo, ...
         tf([regs{2,4} regs{2,2} regs{2,3}], [1 0])*Wo);
grid on;
legend('Исходная W_o', 'ПИД (Биномиальная)', 'ПИД (Баттерворт)');
title('ЛАЧХ и ЛФЧХ разомкнутых систем');
