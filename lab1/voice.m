function voice()
    [yv, fs] = audioread('voice.wav');

    if size(yv, 2) > 1
        yv = yv(:, 1);
    end

    fprintf('fs: %d Гц\n', fs);

    dur = length(yv) / fs;
    fprintf('Длительность: %.2f сек, N: %d\n', dur, length(yv));
    fprintf('Расчетная Fs: %d Гц\n', round(length(yv) / dur));

    dec = 10;
    ydw = resample(yv, 1, dec);
    fsn = fs / dec;

    fprintf('Fs после: %d Гц\n', fsn);

    Yv = fft(yv);
    frv = (0:length(yv)-1) * fs / length(yv);

    Ydw = fft(ydw);
    frdw = (0:length(ydw)-1) * fsn / length(ydw);

    mv = frv <= fs/2;
    mdw = frdw <= fsn/2;

    fig = figure('Name', 'Голос', 'NumberTitle', 'off', 'Position', [100 100 900 600]);
    ax = axes('Parent', fig, 'Position', [0.1 0.25 0.85 0.7]);

    idx = 1;
    plots = {@draw_orig, @draw_down, @draw_wave};

    uicontrol('Style', 'pushbutton', 'String', '<', ...
        'Position', [450 20 60 30], 'Callback', @prv);
    uicontrol('Style', 'pushbutton', 'String', '>', ...
        'Position', [520 20 60 30], 'Callback', @nxt);
    uicontrol('Style', 'pushbutton', 'String', 'Orig', ...
        'Position', [250 20 60 30], 'Callback', @play_orig);
    uicontrol('Style', 'pushbutton', 'String', 'Down', ...
        'Position', [320 20 60 30], 'Callback', @play_down);
    uicontrol('Style', 'pushbutton', 'String', 'Stop', ...
        'Position', [390 20 60 30], 'Callback', @stop_all);

    update();

    function update()
        plots{idx}();
    end

    function nxt(~, ~)
        idx = mod(idx, length(plots)) + 1;
        update();
    end

    function prv(~, ~)
        idx = idx - 1;
        if idx < 1
            idx = length(plots);
        end
        update();
    end

    function play_orig(~, ~)
        clear sound;
        sound(yv, fs);
    end

    function play_down(~, ~)
        clear sound;
        sound(ydw, fsn);
    end

    function stop_all(~, ~)
        clear sound;
    end

    function draw_orig()
        cla(ax);
        plot(ax, frv(mv), abs(Yv(mv)));
        title(ax, 'Оригинал');
        xlabel(ax, 'Частота');
        ylabel(ax, 'Амплитуда');
        grid(ax, 'on');
        xlim(ax, [0 fs/2]);
    end

    function draw_down()
        cla(ax);
        plot(ax, frdw(mdw), abs(Ydw(mdw)), 'Color', [1 0.5 0]);
        title(ax, 'Прореженный');
        xlabel(ax, 'Частота');
        ylabel(ax, 'Амплитуда');
        grid(ax, 'on');
        xlim(ax, [0 fsn/2]);
    end

    function draw_wave()
        cla(ax);
        plot(ax, ydw);
        title(ax, sprintf('Fs=%d Гц', fsn));
        xlabel(ax, 'Отсчеты');
        ylabel(ax, 'Амплитуда');
        grid(ax, 'on');
    end
end