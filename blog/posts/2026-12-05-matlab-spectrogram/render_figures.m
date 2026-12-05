% Regenerate the article figures from the same example as demo.m.
run('demo.m');
set(0, 'CurrentFigure', 1);
exportgraphics(gcf, 'manual-stft.png', 'Resolution', 160);
if exist('spectrogram', 'file') == 2
    set(0, 'CurrentFigure', 2);
    exportgraphics(gcf, 'spectrogram.png', 'Resolution', 160);
end
