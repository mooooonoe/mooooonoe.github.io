레이더가 보낸 chirp가 표적에 반사되어 돌아오면, 수신 신호는 송신 신호보다 늦다. **Stretch processing은 이 시간 지연을 주파수 차이로 바꿔서 읽는 방법**이다. Dechirp 또는 deramp라고도 부른다. 기존 글의 “송신 chirp의 conjugate를 곱한다”는 말이 무엇을 하는지부터 살펴보자.

## 먼저 그림으로 보기

Chirp는 시간에 따라 주파수가 변하는 신호다. 특히 주파수가 일정한 기울기로 변하면 linear FM, 줄여서 LFM chirp라고 한다. 아래는 주파수가 올라가는 up-chirp와 그 파형이 늦게 도착한 모습을 그린 것이다.

![송신 기준 chirp와 지연된 수신 chirp의 순간 주파수 차이](posts/2026-12-05-stretch-processing/chirp-frequency.png)

*개념을 보기 쉽게 만든 합성 예다. 기울기가 100 Hz/s이고 지연이 0.2초라 두 선의 세로 차이는 일정하게 20 Hz다. 실제 펄스는 송신과 수신이 겹치는 구간에서만 비교한다.*

늦게 도착한 chirp는 지금 시각의 송신 chirp보다 **과거의 주파수**를 갖는다. LFM에서는 두 선의 기울기가 같으므로 주파수 차이가 일정하다. 두 신호를 적절히 곱하면 그 **차이 주파수**를 가진 신호를 얻는다. 이것이 beat signal이다.

## 곱하면 왜 주파수 차이가 나올까?

수신 신호와 기준 신호를 각각 복소수로 표현하자. $j=\sqrt{-1}$이고 $\phi$는 phase(위상)다.

$$
r(t)=A e^{j\phi_r(t)},\qquad s_{\mathrm{ref}}(t)=e^{j\phi_{\mathrm{ref}}(t)}
$$

복소 지수는 복소 평면에서 회전하는 화살표다. 여기서는 크기가 1인 기준을 사용했고, $A$는 일정한 반사 크기와 고정 phase를 포함할 수 있는 복소 상수다. 복소 켤레(conjugate)는 허수부의 부호를 뒤집은 값으로, 지수에서는 회전 방향의 부호가 바뀐다.

$$
s_{\mathrm{ref}}^*(t)=e^{-j\phi_{\mathrm{ref}}(t)}
$$

둘을 곱하면 지수의 덧셈 규칙 때문에 phase가 빼진다.

$$
z(t)=r(t)s_{\mathrm{ref}}^*(t)
=A e^{j[\phi_r(t)-\phi_{\mathrm{ref}}(t)]}
$$

주파수는 phase가 1초 동안 몇 바퀴 변하는지이므로 $f(t)=\frac{1}{2\pi}\frac{d\phi(t)}{dt}$다. 따라서 곱한 결과의 주파수는

$$
f_z(t)=f_r(t)-f_{\mathrm{ref}}(t)
$$

가 된다. 즉 **켤레를 곱하는 것은 기준 신호의 phase 회전을 빼는 것**이다. 회전 속도의 차이가 일정하면 곱한 결과는 일정 주파수의 복소 신호가 된다.

![기준과 수신의 phase 그리고 차이 phase를 보여주는 회전 화살표 애니메이션](posts/2026-12-05-stretch-processing/phase-difference.gif)

*왼쪽과 가운데는 각각 기준과 지연된 chirp의 phase, 오른쪽은 두 phase의 차이다. 고정 지연과 같은 slope를 가정했으므로 오른쪽 화살표는 일정한 속도로 회전한다. 회전 방향은 신호를 곱하는 순서에 따라 달라진다.*

실수 cosine 두 개를 곱할 때도 차이 주파수가 나온다. 다만 삼각함수 항등식에 따라 **합 주파수도 함께** 생긴다.

$$
\cos\phi_r\cos\phi_{\mathrm{ref}}
=\frac{1}{2}\cos(\phi_r-\phi_{\mathrm{ref}})
+\frac{1}{2}\cos(\phi_r+\phi_{\mathrm{ref}})
$$

실제 아날로그 mixer에서는 보통 필터로 원하는 차이 성분을 남긴다. 아래 유도는 이상적인 복소 I/Q 신호에 대한 것이므로 위의 합 성분이 없다.

## LFM chirp는 어떤 식일까?

기준 chirp의 순간 주파수가 $f_0$에서 일정한 속도로 증가한다고 **정의**하자.

$$
f_{\mathrm{ref}}(t)=f_0+Kt,\qquad K=\frac{B}{T_c}
$$

$K$는 chirp slope이고 단위는 Hz/s다. $B$는 sweep 대역폭, $T_c$는 sweep 시간이다. $K>0$은 up-chirp, $K<0$은 down-chirp다. 다음 식은 이 순간 주파수를 phase의 시간 미분으로 정의한 뒤 적분해서 얻는다.

$$
\phi_{\mathrm{ref}}(t)=2\pi\int_0^t(f_0+Ku)\,du
=2\pi\left(f_0t+\frac{K}{2}t^2\right)
$$

여기서는 초기 phase를 0으로 놓았다. 따라서 복소 기준 신호는

$$
s(t)=e^{j2\pi(f_0t+Kt^2/2)}
$$

이다. 식의 $t^2$가 이상한 추가 가정이 아니라, **시간에 비례해 변하는 주파수를 적분한 결과**라는 점이 중요하다. $f_0$는 이 표현의 시작 주파수다. 복소 baseband로 옮긴 신호라면 반드시 RF carrier 자체는 아니다.

## delay가 어떻게 beat frequency가 될까?

우선 움직임이 없는 표적 하나를 생각하자. 송수신 신호가 유효하게 겹치는 구간에서 수신 신호가 $\tau$만큼 지연되었다면 $r(t)=A s(t-\tau)$다. 기준의 켤레를 곱하면

$$
\begin{aligned}
z(t)&=A s(t-\tau)s^*(t)\\
&=A\exp\left\{j2\pi\left[f_0(t-\tau)+\frac{K}{2}(t-\tau)^2-f_0t-\frac{K}{2}t^2\right]\right\}\\
&=A\exp\left\{j2\pi\left[-K\tau t-f_0\tau+\frac{K\tau^2}{2}\right]\right\}
\end{aligned}
$$

$t^2$ 항끼리 사라졌다. 대괄호에서 시간에 비례하는 항의 계수가 바로 주파수이므로

$$
\boxed{f_b=-K\tau}
$$

다. 나머지 $-f_0\tau+K\tau^2/2$는 시간에 따라 변하지 않는 phase다. 이 글은 **수신 × 기준의 켤레**로 정의했다. 기준 × 수신의 켤레로 계산하면 beat 부호가 반대로 바뀐다. 부호를 무시하고 공식만 외우면 구현에서 혼동하기 쉽다.

![기준 chirp, 지연된 chirp와 dechirp된 일정 주파수 파형](posts/2026-12-05-stretch-processing/waveforms.png)

*합성 복소 신호의 실수부를 그린 예다. 기울기 400 Hz/s, 지연 0.05초로 설정했으므로 결과의 부호 있는 주파수는 −20 Hz다. 실수부만 보면 회전 방향은 구별할 수 없어 20 Hz 파형으로 보인다. 이 그림은 비교 과정을 보이기 위해 두 chirp가 전체 구간에서 정의된 이상화 예다.*

여기까지는 일정 delay, 일정 slope, 단일 표적을 가정했다. 실제 유한 pulse에서는 지연 때문에 수신 pulse와 reference가 겹치는 시간만 사용할 수 있다. 겹치는 시간이 짧아지면 FFT peak의 모양과 분리 능력도 달라진다.

## beat에서 거리까지: 숫자로 계산해 보기

송신기와 수신기가 같은 위치인 monostatic radar에서는 신호가 표적까지 갔다 돌아오므로

$$
\tau=\frac{2R}{c},\qquad R=\frac{c\tau}{2}
$$

다. $c$는 전파 속도, $R$은 표적까지의 거리다. 움직임을 무시하고 $K>0$일 때 위의 부호 규약에 대입하면

$$
R=-\frac{cf_b}{2K}
$$

를 얻는다. 예를 들어 $c=3\times10^8$ m/s, $B=100$ MHz, $T_c=1$ ms이면 $K=10^{11}$ Hz/s다. 표적이 150 m에 있으면 왕복 지연은 1 µs이고, beat는 −100 kHz다.

![150 m 표적에 대한 dechirp FFT에서 마이너스 100 kHz peak](posts/2026-12-05-stretch-processing/beat-spectrum.png)

*이상적인 복소 수신 신호를 사용한 합성 예다. −100 kHz peak를 위 식에 넣으면 150 m가 된다. 그림은 지연된 chirp가 전체 관측 구간에 걸쳐 정의된 경우다.*

여기서 FFT의 역할은 chirp 자체에서 바로 거리를 읽는 것이 아니라, **dechirp 후 남은 beat의 주파수를 측정하는 것**이다. 복소 beat의 부호를 살리려면 양측 스펙트럼을 확인해야 한다.

## Doppler가 있으면 왜 복잡해질까?

표적이 움직여 수신 신호에 Doppler frequency $f_D$가 추가된다고 근사하자.

$$
r(t)\approx A s(t-\tau)e^{j2\pi f_Dt}
$$

이 모델은 한 관측 구간에서 delay와 Doppler가 거의 일정하고, 이동에 따른 시간 스케일 변화를 주파수 이동으로 근사할 수 있을 때 쓴다. 앞의 식에 $e^{j2\pi f_Dt}$가 곱해지므로 결과는

$$
\boxed{f_b=f_D-K\tau}
$$

다. 한 번의 up-chirp에서 beat 하나를 측정해도 미지수 $f_D$와 $\tau$가 둘이다. 예를 들어 $K=10^{11}$ Hz/s에서 −100 kHz는 정지한 150 m 표적뿐 아니라, $f_D=+40$ kHz인 210 m 표적에서도 나올 수 있다. 210 m의 지연은 1.4 µs라서 $40-140=-100$ kHz다.

![여러 Doppler에 대한 거리와 beat 관계와 같은 beat가 만드는 여러 가능성](posts/2026-12-05-stretch-processing/ambiguity.png)

*서로 다른 Doppler 곡선과 수평 점선이 만나는 지점은 모두 같은 −100 kHz beat를 만든다. 예시는 원리를 드러내기 위해 큰 Doppler를 사용했다.*

Doppler를 무시하고 거리를 계산하면 $\hat R=-cf_b/(2K)=R-cf_D/(2K)$가 되어 오차가 생긴다. 이것을 range–Doppler coupling이라고 한다. 이 문제를 풀려면 추가 정보가 필요하다. 예를 들어 반복 chirp의 **slow-time phase**로 Doppler를 추정하거나, 같은 크기의 up/down slope에 대한 두 beat를 비교한다.

Up/down을 비교하는 간단한 이상 모델에서는 두 관측 사이 $\tau$와 $f_D$가 같고 같은 표적을 짝지었다고 할 때

$$
f_{b,\mathrm{up}}=f_D-K\tau,\qquad
f_{b,\mathrm{down}}=f_D+K\tau
$$

이므로 $f_D=(f_{b,\mathrm{up}}+f_{b,\mathrm{down}})/2$, $\tau=(f_{b,\mathrm{down}}-f_{b,\mathrm{up}})/(2K)$다. 여러 표적이 있으면 어느 up beat와 down beat가 같은 표적인지 짝짓기가 어려울 수 있다.

## 왜 stretch라고 부르고, 언제 유용할까?

원래 넓은 대역의 chirp를 reference와 섞으면 관심 거리 구간의 반사파가 비교적 좁은 beat 주파수 구간에 모일 수 있다. 시간 delay의 차이를 저주파 sinusoid의 주파수 차이로 펼쳐서 읽는다는 맥락에서 stretch라고 부른다. 이는 신호의 물리적 시간을 단순히 늘린다는 뜻은 아니다. Dechirp는 chirp의 주파수 변화를 제거하는 단계를 가리키며, stretch processing은 그 단계와 필터링·주파수 분석을 포함하는 처리 구조로 쓰이기도 한다.

특정 기준 거리의 지연 $\tau_{\rm ref}$에 맞춰 $s(t-\tau_{\rm ref})$를 reference로 선택하면, 위와 같은 규약에서

$$
f_b=f_D-K(\tau-\tau_{\rm ref})
$$

가 된다. 즉 reference 거리 부근의 delay 차이를 작은 beat로 옮길 수 있다. 관심 거리 범위, Doppler 범위, 필터 여유와 I/Q 또는 실수 샘플링을 함께 고려해 필요한 beat 대역과 샘플링 속도를 정한다. 아날로그에서 dechirp와 필터링을 ADC 전에 수행하면 일부 구조에서 ADC와 후속 처리 부담을 줄일 수 있다. 이미 광대역 신호를 디지털로 샘플링한 후 dechirp한다면 앞단 ADC의 요구 속도가 소급해서 줄어드는 것은 아니다.

## MATLAB으로 직접 해 보기

아래 코드는 150 m, 정지 표적의 이상적인 복소 chirp를 만든다. 유한 pulse 경계는 생략하고, 두 파형이 전체 관측 구간에 수학적으로 정의되어 있다고 가정한다. 그래서 $t<\tau$에서도 지연된 chirp 값을 계산한다. 실제 펄스의 수신 가능 구간과 필터는 따로 모델링해야 한다.

```matlab
c = 3e8;
B = 100e6;                  % sweep bandwidth (Hz)
Tc = 1e-3;                  % sweep time (s)
K = B/Tc;                   % chirp slope (Hz/s)
R = 150;                    % range (m)
tau = 2*R/c;                % round-trip delay (s)
fD = 0;                     % Doppler (Hz)

Fs = 1e6;                   % sample rate of this simulation (Hz)
N = 1000;
t = (0:N-1).'/Fs;
reference = exp(1j*pi*K*t.^2);
received = exp(1j*pi*K*(t-tau).^2).*exp(1j*2*pi*fD*t);
beat = received .* conj(reference); % received × conjugate(reference)

Y = fftshift(fft(beat));
f = (-floor(N/2):ceil(N/2)-1).' * Fs/N;
[~, idx] = max(abs(Y));
fb = f(idx);
R_if_stationary = -c*fb/(2*K);
fprintf('Beat = %.1f kHz, range assuming fD=0: %.1f m\n', ...
    fb/1e3, R_if_stationary);
plot(f/1e3, abs(Y)/N); grid on;
xlim([-150 -50]); xlabel('Beat frequency (kHz)');
ylabel('Normalized magnitude');
```

출력되는 beat frequency는 −100 kHz, 정지 표적을 가정한 거리는 150 m다. `fD`를 40 kHz로 바꾸면 beat는 −60 kHz가 되고, Doppler를 무시한 거리 추정값은 90 m가 된다. 실제 거리는 여전히 150 m이므로 Doppler를 무시해 60 m의 오차가 생긴다.

**이 코드는 수학적인 디지털 시뮬레이션**이다. 광대역 chirp를 실제 ADC가 1 MHz로 직접 정확히 샘플링할 수 있다는 뜻이 아니다. 연속시간 모델을 샘플 시각에서 각각 계산한 뒤 곱을 구한 것이다. 아날로그 dechirp 후에 beat를 샘플링하는 실제 수신 구조와 구분해야 한다.

## 참고 자료

- [MathWorks, Stretch Processing](https://www.mathworks.com/help/phased/ug/stretch-processing.html) — 기준 거리와 stretch processing의 원리
- [MathWorks, Range Estimation Using Stretch Processing](https://www.mathworks.com/help/phased/ug/range-estimation-using-stretch-processing.html) — pulse LFM을 이용한 거리 추정 예제
- [MathWorks, Range-Doppler Response](https://www.mathworks.com/help/phased/ug/range-doppler-response.html) — fast-time과 slow-time 처리
- [그림과 GIF 생성 코드](posts/2026-12-05-stretch-processing/plot.py) — 이 글의 합성 데이터
- [FM 레이더의 delay와 Doppler 추정](post.html?p=2026-12-05-fm-doppler) — 관련 글
