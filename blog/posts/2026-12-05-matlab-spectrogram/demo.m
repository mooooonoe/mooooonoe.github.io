%% Complex baseband example: spectrogram and a manual STFT
clear; close all; clc;
Fs = 2000;                     % sample rate [Hz]
t = (0:2*Fs-1).' / Fs;        % 2 seconds, column vector
rng(7);
f0 = -300; f1 = 400; T = 2; % instantaneous frequency sweeps [Hz]
phase = 2*pi*(f0*t + (f1-f0)/(2*T)*t.^2);
x = exp(1j*phase) + 0.5*exp(1j*2*pi*150*t) ...
    + 0.15*(randn(size(t)) + 1j*randn(size(t)))/sqrt(2);

L = 256; noverlap = 192; hop = L-noverlap; Nfft = 512;
n = (0:L-1).';
w = 0.5 - 0.5*cos(2*pi*n/L); % periodic Hann; no toolbox required
starts = 1:hop:(numel(x)-L+1);
S_manual = zeros(Nfft, numel(starts));
for k = 1:numel(starts)
    segment = x(starts(k):starts(k)+L-1);
    shifted = fftshift(fft(segment .* w, Nfft));
    S_manual(:,k) = circshift(shifted, -1); % MATLAB centered convention
end
f_manual = (-Nfft/2+1:Nfft/2).' * Fs/Nfft; % Nfft is even
t_manual = (starts-1 + L/2)/Fs;            % segment-center convention
P_manual = abs(S_manual).^2;
P_dB = 10*log10(P_manual/max(P_manual(:)) + eps);
figure;
imagesc(t_manual, f_manual, P_dB); axis xy;
xlabel('Time (s)'); ylabel('Frequency (Hz)');
title('Manual STFT: relative power (dB)');
colorbar; caxis([-60 0]); ylim([-600 600]);

%% Compare with Signal Processing Toolbox, if available
if exist('spectrogram','file') == 2
    [S,f,ts] = spectrogram(x,w,noverlap,Nfft,Fs,'centered');
    P = abs(S).^2;
    figure;
    imagesc(ts,f,10*log10(P/max(P(:)) + eps)); axis xy;
    xlabel('Time (s)'); ylabel('Frequency (Hz)');
    title('spectrogram: relative power (dB)');
    colorbar; caxis([-60 0]); ylim([-600 600]);
    fprintf('Maximum STFT difference: %.3g\n', max(abs(S(:)-S_manual(:))));
    fprintf('Maximum frequency-axis difference: %.3g Hz\n', max(abs(f(:)-f_manual(:))));
    fprintf('Maximum time-axis difference: %.3g s\n', max(abs(ts(:)-t_manual(:))));
else
    fprintf('spectrogram unavailable; manual STFT is shown.\n');
end
