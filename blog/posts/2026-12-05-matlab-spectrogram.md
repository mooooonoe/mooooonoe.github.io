레이더나 소나에서 수신 신호를 분석하다 보면 주파수가 시간에 따라 어떻게 바뀌는지 보고 싶을 때가 있다. 표적의 Doppler가 변하거나, 송신한 chirp가 반사되어 돌아오는 상황을 떠올려 보자. 신호 전체에 FFT를 한 번 적용하면 어떤 주파수가 들어 있는지는 볼 수 있지만, **언제** 나타났는지는 구별하기 어렵다.

스펙트로그램은 신호를 짧게 잘라 각 구간의 스펙트럼을 차례로 보여준다. 이 글에서는 MATLAB의 `spectrogram` 함수를 사용해 보고, 같은 계산을 직접 구현해 각 단계가 무엇을 하는지도 살펴본다. 전체 실행 코드는 [demo.m](posts/2026-12-05-matlab-spectrogram/demo.m)에 있다.

## 먼저 그림을 읽어 보자

가로축은 시간, 세로축은 주파수, 색은 각 시간과 주파수에서의 신호 크기를 나타낸다. 주파수가 일정한 성분은 가로선으로, 시간이 지남에 따라 주파수가 증가하는 성분은 오른쪽 위로 올라가는 선으로 나타난다. 색은 표시 방식에 따라 크기, 전력, 전력 스펙트럼 밀도(PSD) 등을 뜻할 수 있으므로 colorbar의 기준을 확인해야 한다.

예제로 복소 기저대역 신호를 만들자. 여기서 주파수는 반송파 자체가 아니라 기저대역에서의 주파수다. 실제 레이더나 소나 수신 데이터를 모델링한 것은 아니고, 두 성분을 구분해 보기 위한 합성 신호다.

```matlab
Fs = 2000;                     % 샘플링 주파수 [Hz]
t = (0:2*Fs-1).' / Fs;        % 0초부터 2초 직전까지
rng(7);                        % 난수 재현
f0 = -300; f1 = 400; T = 2;
phase = 2*pi*(f0*t + (f1-f0)/(2*T)*t.^2);
x = exp(1j*phase) + 0.5*exp(1j*2*pi*150*t) ...
    + 0.15*(randn(size(t)) + 1j*randn(size(t)))/sqrt(2);
```

첫 번째 성분의 순간 주파수는 약 -300 Hz에서 400 Hz까지 증가하고, 두 번째 성분은 150 Hz로 일정하다. 마지막 항은 복소 잡음이다. 따라서 그림에서 대각선과 150 Hz 부근의 가로선을 기대할 수 있다. 둘이 만나는 부분은 겹쳐 보인다.

## `spectrogram` 함수로 그리기

`L`개의 샘플을 한 구간으로 보고, 이웃한 구간은 `noverlap`개만큼 겹친다. 아래 코드는 앞에서 만든 `x`에 이어서 실행한다.

```matlab
L = 256;                       % 구간 길이 [sample]
noverlap = 192;                % 겹치는 샘플 수
Nfft = 512;                    % FFT 점 수
n = (0:L-1).';
w = 0.5 - 0.5*cos(2*pi*n/L); % periodic Hann window

[S, f, ts] = spectrogram(x, w, noverlap, Nfft, Fs, 'centered');
P = abs(S).^2;
P_dB = 10*log10(P/max(P(:)) + eps);
imagesc(ts, f, P_dB); axis xy;
xlabel('Time (s)'); ylabel('Frequency (Hz)');
title('Spectrogram: relative power (dB)');
colorbar; caxis([-60 0]); ylim([-600 600]);
```

실행하면 다음과 같은 그림이 나온다. 노란 대각선은 주파수가 증가하는 성분, 150 Hz의 가로선은 일정한 주파수 성분이다. 둘은 약 1.29초에서 만난다. 파란 배경은 예제에 넣은 잡음이며 색은 그림에서 가장 강한 값에 대한 상대 크기다.

![MATLAB spectrogram 함수의 실행 결과: 시간에 따라 증가하는 주파수와 150 Hz 고정 성분](posts/2026-12-05-matlab-spectrogram/spectrogram.png)

`spectrogram`은 Signal Processing Toolbox가 필요하다. 출력 `S`는 복소수 STFT 행렬이고, **열은 시간 구간, 행은 주파수 bin**에 대응한다. `f`는 Hz, `ts`는 초 단위의 축이다. `'centered'`는 음수 주파수와 양수 주파수를 0을 중심으로 배열하므로 복소 I/Q 데이터에 유용하다. `axis xy`는 주파수가 아래에서 위로 증가하도록 한다.

여기서는 가장 큰 $|S|^2$를 기준으로 0 dB로 정규화했다. 따라서 colorbar는 **상대 전력**이며 절대 전력이나 PSD가 아니다. 전력에 `10*log10`을 적용한 것은 진폭에 `20*log10`을 적용하는 것과 대응한다. `eps`는 0의 로그를 피하기 위해 더했다. `caxis([-60 0])`은 표시 범위를 제한할 뿐 원본 데이터를 바꾸지 않는다.

## 직접 계산하면 무슨 일이 일어날까

STFT(Short-Time Fourier Transform)는 각 구간에 window를 곱하고 FFT를 적용한 결과다. 샘플 인덱스 $n$, 구간 번호 $m$, 이동 간격 $H$, FFT 주파수 bin $k$에 대해 다음처럼 쓸 수 있다.

$$
X[m,k] = \sum_{n=0}^{L-1} x[n+mH]w[n]e^{-j2\pi kn/N_{\mathrm{FFT}}}
$$

이 글에서 스펙트로그램은 $|X[m,k]|^2$를 표시한 것이다. Hann window는 구간의 양 끝을 부드럽게 줄여 잘라낸 경계 때문에 생기는 spectral leakage를 완화한다. 다만 window를 바꾸면 주파수 방향으로 퍼지는 폭과 주변 leakage 사이의 특성도 바뀐다.

같은 `x`, `Fs`, `L`, `noverlap`, `Nfft`, `w`를 사용해 직접 구현하자.

```matlab
hop = L - noverlap;
starts = 1:hop:(numel(x)-L+1); % 완전한 구간만 사용
S_manual = zeros(Nfft, numel(starts));

for k = 1:numel(starts)
    segment = x(starts(k):starts(k)+L-1);
    windowed = segment .* w;
    shifted = fftshift(fft(windowed, Nfft));
    S_manual(:,k) = circshift(shifted, -1); % spectrogram의 centered 순서
end

% 아래 주파수 축은 Nfft가 짝수인 경우
f_manual = (-Nfft/2+1:Nfft/2).' * Fs/Nfft;
t_manual = (starts-1 + L/2)/Fs;
P_manual = abs(S_manual).^2;
P_dB = 10*log10(P_manual/max(P_manual(:)) + eps);
imagesc(t_manual, f_manual, P_dB); axis xy;
xlabel('Time (s)'); ylabel('Frequency (Hz)');
colorbar; caxis([-60 0]); ylim([-600 600]);
```

직접 계산한 결과도 같은 두 선을 보여준다.

![직접 계산한 STFT의 실행 결과: 함수 결과와 같은 대각선과 150 Hz 고정 성분](posts/2026-12-05-matlab-spectrogram/manual-stft.png)

반복문은 구간을 하나씩 잘라 window를 곱하고 FFT 결과를 한 열에 저장한다. `fftshift`는 FFT 결과의 음수 주파수 부분을 앞으로 옮겨 주파수 축의 가운데에 0 Hz가 오게 한다. 짝수 길이에서 `spectrogram`의 `centered`는 Nyquist bin을 맨 앞의 -Fs/2 대신 맨 끝의 +Fs/2로 표시하므로, `circshift`로 한 칸 옮겨 동일한 순서로 맞춘다. 두 Nyquist 표기는 이산 시간에서 같은 bin이다. `Nfft`가 `L`보다 크면 FFT 전에 부족한 부분은 0으로 채워진다. 마지막에 구간 길이를 채우지 못하는 샘플은 이 예제에서 버린다. 시간 축에는 각 구간의 중심을 쓰며 `spectrogram`의 시간 축과 비교하기 위한 관례로 계산했다.

같은 설정으로 계산했다면 복소 STFT 자체를 비교할 수 있다. `demo.m`은 두 행렬과 축의 최대 차이를 출력한다.

```matlab
fprintf('STFT 최대 차이: %.3g\n', max(abs(S(:)-S_manual(:))));
```

MATLAB R2025a에서 전체 예제를 실행했을 때 명령 창에는 다음과 같이 출력됐다.

```text
Maximum STFT difference: 0
Maximum frequency-axis difference: 0 Hz
Maximum time-axis difference: 0 s
```

같은 계산과 축 정렬을 사용했기 때문에 이 실행에서는 완전히 일치했다. 다른 환경에서는 작은 부동소수점 오차가 생길 수 있다. 차이가 크다면 window의 형태, 겹침, FFT 길이, 주파수 정렬과 마지막 구간 처리가 같은지 먼저 확인하자.

## 숫자를 바꾸면 그림이 어떻게 달라질까

- **구간 길이 `L`**: 현재 256/2000 = 0.128초다. 길게 잡으면 가까운 주파수 성분을 구분하는 데 유리하지만, 빠른 시간 변화가 한 구간 안에서 뭉개진다. 짧게 잡으면 시간 변화는 잘 보이지만 주파수 구분은 어려워진다.
- **겹침 `noverlap`**: 이동 간격은 `L-noverlap`이다. 현재 64샘플, 즉 0.032초마다 새 열을 만든다. 겹침을 늘리면 시간축이 촘촘해지지만 window 길이가 정하는 시간 분해능이 그만큼 좋아지는 것은 아니다. 계산량도 늘어난다.
- **FFT 길이 `Nfft`**: 인접 bin 간격은 `Fs/Nfft`이므로 현재 약 3.91 Hz다. `L`을 고정하고 zero padding만 늘리면 주파수 축의 표본은 촘촘해지지만, 실제로 구분할 수 있는 가까운 두 성분의 분해능이 그만큼 좋아지는 것은 아니다.
- **샘플링 주파수 `Fs`**: 시간과 주파수 축을 정한다. 실제 데이터의 샘플링 주파수를 써야 축이 올바르다. 복소 기저대역의 표시 범위는 대략 $-F_s/2$부터 $F_s/2$까지다.

직접 `L`을 128과 512로 바꾸고, 겹침을 각각 `3*L/4`로 맞춰 비교해 보자. `Nfft`는 `L` 이상인 짝수로 두면 위 코드의 축을 그대로 사용할 수 있다.

## 레이더·소나 데이터에 적용할 때

실제 I/Q 데이터를 `x`에 넣을 때는 어떤 축을 시간으로 분석하는지 먼저 확인하자. 예를 들어 레이더에서 **한 range bin의 pulse 간 복소 샘플**을 시간 순서대로 모아 Doppler 변화를 보고 싶다면 `Fs`는 ADC 샘플링 주파수가 아니라 그 샘플들의 시간 간격에 해당하는 pulse repetition frequency(PRF)다. 반면 한 pulse 내부의 fast-time 신호를 분석한다면 그 샘플링 주파수를 사용한다. 소나도 마찬가지로 선택한 시계열의 실제 샘플 간격이 기준이다.

스펙트로그램의 주파수는 입력 시계열의 주파수다. 이를 곧바로 속도라고 부르려면 반송파, 송수신 기하, 부호 정의 등을 알아야 한다. 정지한 monostatic 레이더의 경우 접근 속도를 양수로 정의하면 흔히 $f_D=2v/\lambda$를 쓰지만, I/Q 및 혼합 convention에 따라 표시 부호는 달라질 수 있다. PRF로 샘플링한 pulse 간 Doppler에는 aliasing도 생길 수 있다.

실수 신호라면 양수와 음수 주파수가 대칭이다. 반면 복소 I/Q는 두 쪽을 구별할 수 있으므로 음수 주파수를 무심코 버리지 않는 편이 좋다. 또 `abs(S).^2`를 전체 최댓값으로 나눈 그림은 보기에는 편하지만 측정값의 절대 크기를 비교하는 용도는 아니다. 절대값이나 PSD가 필요하다면 window 정규화, 단측/양측 스케일과 단위를 명확히 정하고 함수의 `ps` 출력 설명을 확인하자.

참고: [MathWorks `spectrogram` 문서](https://www.mathworks.com/help/signal/ref/spectrogram.html), [스펙트로그램 계산과 스케일링](https://www.mathworks.com/help/signal/ug/spectrogram-computation-with-signal-processing-toolbox.html).
