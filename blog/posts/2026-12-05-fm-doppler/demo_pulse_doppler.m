% Synthetic coherent pulsed LFM: matched filtering + slow-time Doppler FFT.
% Uses base MATLAB functions. Convention: positive fd
% produces positive phase rotation in the received complex IQ signal.
clear; rng(17);
fs = 16384; M = 256; pri = 512; P = 32; delay = 72; fd = 7; B = 3500;
Tp = M/fs; t = (0:M-1).'/fs; k = B/Tp;
ref = exp(1j*pi*k*(t-Tp/2).^2);
y = complex(zeros(pri,P));
for p = 0:P-1
    n = p*pri + delay + (0:M-1).';
    y(delay+(1:M),p+1) = ref .* exp(1j*2*pi*fd*n/fs);
end
y = y + 0.28/sqrt(2)*(randn(size(y))+1j*randn(size(y)));
% Explicit linear correlation: convolution with conjugate time-reversed ref.
% Index M corresponds to zero delay; retain nonnegative, fully overlapping lags.
lags = 0:(pri-M);
rangeIQ = complex(zeros(numel(lags),P));
for p = 1:P
    z = conv(y(:,p),conj(flipud(ref)));
    rangeIQ(:,p) = z(M+lags);
end
RD = fftshift(fft(rangeIQ,[],2),2);
fdAxis = (-P/2:P/2-1)*(fs/pri)/P;
[~,idx] = max(abs(RD(:))); [rangeBin,dopplerBin] = ind2sub(size(RD),idx);
fprintf('Estimated delay %.4f ms, Doppler %.3f Hz\n', 1e3*lags(rangeBin)/fs, fdAxis(dopplerBin));
figure; imagesc(1e3*lags/fs,fdAxis,20*log10(max(abs(RD.')./max(abs(RD(:))),1e-4)));
axis xy; caxis([-50 0]); colorbar; xlabel('Delay (ms)'); ylabel('Doppler (Hz)'); title('Matched filter + slow-time FFT');
