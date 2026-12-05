MATLAB에서 `fft(x)`를 실행하면 결과는 나오는데, 가로축은 1번부터 시작하는 배열 인덱스다. 예제에서는 여기에 샘플링 주파수를 곱하고, 절반을 자르거나 `fftshift`까지 한다. 왜 그럴까?

이 글에서는 시간축의 샘플이 어떻게 주파수축의 숫자가 되는지부터 살펴본다. 특히 **샘플링 주파수 $F_s$, 실제 데이터 개수 $L$, FFT 길이 $N$, 반송파 주파수 $f_c$는 서로 다른 값**이다. 마지막에는 바로 실행할 수 있는 MATLAB 예제도 넣었다.

## 1. Fourier transform은 무엇을 찾을까?

주파수는 신호가 1초에 몇 번 반복되는지다. 10 Hz는 1초에 10번 반복된다. 여러 주파수의 파형이 섞인 신호를 생각해 보자.

$$
x(t)=2\cos(2\pi\cdot 50t)+0.5\cos(2\pi\cdot 120t)
$$

시간축에서 보면 두 파형이 합쳐진 복잡한 모양이지만, 주파수축에서는 50 Hz와 120 Hz 성분을 확인할 수 있다. Fourier transform은 각 주파수의 복소 지수파와 신호를 비교해 그 주파수 성분의 크기와 phase(위상)를 구한다.

$$
X(f)=\int_{-\infty}^{\infty}x(t)e^{-j2\pi ft}\,dt
$$

여기서 $j=\sqrt{-1}$이다. $e^{-j2\pi ft}$를 곱해 해당 주파수의 회전을 상쇄한 뒤 더한다고 생각해 보자. 신호에 같은 주파수 성분이 있으면 그 성분이 잘 누적되고, 다른 주파수 성분은 회전하면서 서로 상쇄되는 경향이 있다. 결과 $X(f)$는 복소수다. $|X(f)|$는 크기, $\arg X(f)$는 phase를 나타낸다. 일반적인 신호에서는 적분이 일반 함수가 아닌 분포로 해석되기도 하지만, 여기서는 유한한 데이터의 계산에 집중한다.

![시간축의 합성 신호와 주파수축에서 나타나는 두 peak](posts/2026-12-05-fft-basics/time-frequency.png)

*위는 두 cosine을 더한 시간 파형의 일부, 아래는 같은 1초 데이터의 단측 진폭 스펙트럼이다. 합성 신호의 50 Hz 진폭은 2, 120 Hz 진폭은 0.5다.*

### 이 식은 어디서 나왔을까?

출발점은 임의로 선택한 $e^{-j2\pi ft}$와 신호를 곱해 더해 보겠다는 **분석의 정의**다. 이것이 유용한 이유는 주파수가 같은 파형은 서로 잘 맞고, 다른 파형은 서로 상쇄되기 때문이다. 예를 들어 유한한 시간 $T$에 대해 신호가 $x(t)=A e^{j2\pi f_0t}$라면 후보 $f$와의 비교는

$$
C_T(f)=\int_0^T A e^{j2\pi f_0t}e^{-j2\pi ft}\,dt
=A\int_0^T e^{j2\pi(f_0-f)t}\,dt
$$

이다. $f=f_0$이면 적분 안이 상수 $A$라서 $C_T(f_0)=AT$다. $f\ne f_0$이면 회전하는 벡터를 더한 결과는 일반적으로 완전히 0은 아니지만, $T$가 길어질수록 일치한 경우에 비해 상쇄되는 경향이 있다. 특히 $(f_0-f)T$가 0이 아닌 정수면 정확히 한 바퀴 이상의 정수 바퀴를 돌아 적분값이 0이다. 이 유한 시간 비교를 무한 시간의 적분으로 정의한 것이 위 Fourier transform이다. 계산할 때는 무한한 실측 데이터가 없으므로 유한한 구간을 사용한다.

복소 지수를 쓰는 근거는 Euler 공식 $e^{j\theta}=\cos\theta+j\sin\theta$다. 사인과 코사인을 한 번에 표현하고 phase 회전을 곱셈으로 다룰 수 있다. 복소수는 계산의 표현 방식이며, 실수 파형도 이렇게 분석할 수 있다.

### 주파수와 phase, 그리고 미분

파형의 각도인 phase를 $\phi(t)$ rad라고 하면, 한 바퀴는 $2\pi$ rad이므로 순간 주파수는

$$
f(t)=\frac{1}{2\pi}\frac{d\phi(t)}{dt}\quad\text{(Hz)}
$$

로 정의한다. 예를 들어 $\phi(t)=2\pi f_0t+\phi_0$이면 기울기가 $2\pi f_0$이므로 주파수는 $f_0$다. 반대로 주파수를 알면 phase 변화량은 적분해 $\phi(t)-\phi(0)=2\pi\int_0^t f(u)\,du$로 구한다. 이 관계는 phase가 시간에 따라 미분 가능한 복소 지수 또는 그에 대응하는 진동을 생각한 것이다. FFT가 직접 미분을 하는 것은 아니다.

## 2. 연속 신호를 샘플로 바꾸면

샘플링 주파수 $F_s$는 **1초에 몇 개의 값을 측정했는지**다. 샘플 간격과 $n$번째 샘플의 시간은

$$
T_s=\frac{1}{F_s},\qquad t_n=\frac{n}{F_s},\qquad x[n]=x\!\left(\frac{n}{F_s}\right)
$$

이다. 예를 들어 $F_s=1000$ Hz면 1 ms마다 하나씩 저장한다. 연속된 $L$개 샘플의 DFT에 대응하는 관측 길이는 $T=L/F_s$다. 첫 샘플부터 마지막 샘플까지의 시간 차이는 정확히 $(L-1)/F_s$이지만, 각 샘플을 한 샘플 간격에 대응시키는 DFT의 주기 길이는 $L/F_s$다.

![연속 파형과 일정 간격으로 찍은 샘플](posts/2026-12-05-fft-basics/sampling.png)

*3 Hz 파형을 초당 16번 샘플링한 합성 예다. 점 사이의 시간은 $1/16$초다. 점만 저장되므로 원래 파형에 관한 모든 정보를 자동으로 알 수 있는 것은 아니다.*

## 3. DFT와 FFT: 인덱스가 Hz가 되는 이유

DFT는 유한한 샘플을 여러 이산 주파수 성분과 비교한다. 우선 데이터 길이와 FFT 길이가 모두 $N$이라고 하면:

$$
X[k]=\sum_{n=0}^{N-1}x[n]e^{-j2\pi kn/N},\qquad k=0,1,\ldots,N-1
$$

FFT는 이 DFT를 효율적으로 계산하는 알고리즘이다. 식의 $k$는 Hz가 아니라 **주파수 bin 번호**다. 비교 파형 $e^{j2\pi kn/N}$은 한 샘플마다 $k/N$회전한다. 1초에 $F_s$샘플이므로 초당 회전 수, 즉 Hz로 바꾸면

$$
\boxed{f_k=\frac{kF_s}{N}},\qquad
\boxed{\Delta f=\frac{F_s}{N}}
$$

이다. 이 $f_k$는 우선 0부터 $F_s$ 미만으로 표시한 값이다. 뒤에서 보듯 절반 이후는 보통 음의 주파수로 해석한다. MATLAB의 배열 인덱스는 1부터 시작하므로 `X(k+1)`이 수식의 $X[k]$다. `fft`에는 $F_s$를 전달하지 않으니, 함수가 결과를 알아서 Hz로 표시할 수는 없다.

### DFT 식은 어떻게 만들었을까?

먼저 $N$개 샘플이 한 구간을 이루고 그 구간이 반복된다고 생각하자. 그 구간 안에서 정확히 $k$바퀴 회전하는 기준 파형은 $e^{j2\pi kn/N}$이다. 신호에 반대 방향으로 도는 켤레 $e^{-j2\pi kn/N}$를 곱해 $N$개를 더하면 그 기준과 얼마나 맞는지 측정할 수 있다. 이것이 위 DFT 합의 구성이다.

서로 다른 두 정수 bin $k,\ell$의 기준을 비교하면 등비수열의 합에 의해

$$
\sum_{n=0}^{N-1} e^{j2\pi(\ell-k)n/N}=
\begin{cases}N,&\ell=k\\0,&\ell\ne k\end{cases}
\qquad (0\le k,\ell<N)
$$

이다. 서로 다른 bin의 기준은 **직교**하므로 서로 섞이지 않는다. 같은 bin은 $N$번 누적되기에 역변환에서 $1/N$을 곱한다. MATLAB의 `fft`는 정방향에 이 정규화를 넣지 않는다. 다른 문헌에서는 정방향과 역방향에 상수를 다르게 배분하기도 한다.

이를 실제 주파수로 바꾸면 $k$바퀴를 도는 시간은 $N/F_s$초이므로 $f_k=k/(N/F_s)=kF_s/N$이다. 즉 눈금 간격은 관측 구간에 딱 한 바퀴가 더 들어가는 주파수 차이다.

![일치하는 주파수와 일치하지 않는 주파수의 복소 누적 경로 애니메이션](posts/2026-12-05-fft-basics/correlation.gif)

*합성 복소 신호는 8 Hz, 샘플링은 64 Hz, 총 128개 샘플이다. 각 프레임은 샘플을 더한 누적합을 전체 샘플 수로 나눈 값이다. 8 Hz 후보는 회전을 상쇄해 오른쪽으로 쌓인다. 9 Hz 후보는 회전이 남아 원을 그리며 상쇄된다. 이 두 주파수는 선택한 2초 관측에서 정확히 직교한다.*

예를 들어 $F_s=1000$ Hz, $N=L=1000$이면 $\Delta f=1$ Hz다. $k=50$은 50 Hz이고 MATLAB에서는 `X(51)`이다. $k=999$를 999 Hz라고 쓸 수도 있지만, 샘플에서는 −1 Hz와 구별되지 않는다. 이유는 다음과 같다.

## 4. 왜 음의 주파수와 반쪽이 나올까?

복소 지수 $e^{j2\pi ft}$는 복소 평면에서 회전한다. 양의 주파수는 한 방향, 음의 주파수는 반대 방향의 회전이다. 실수 cosine은 두 방향의 회전을 더한 것이다.

$$
\cos(2\pi f_0t)=\frac{e^{j2\pi f_0t}+e^{-j2\pi f_0t}}{2}
$$

따라서 50 Hz cosine에는 +50 Hz와 −50 Hz 성분이 함께 있다. 또 샘플 시각에서 $f$와 $f+mF_s$는 정수 $m$에 대해 같은 값이다.

$$
e^{j2\pi(f+mF_s)n/F_s}=e^{j2\pi fn/F_s}
$$

이 주기성 때문에 $F_s=1000$ Hz에서 999 Hz와 −1 Hz의 샘플은 같다. 짝수 $N$일 때 MATLAB FFT의 순서는 다음처럼 해석한다.

| bin $k$ | 대응 주파수 |
| --- | --- |
| $0$ | 0 Hz, DC |
| $1,\ldots,N/2-1$ | $\Delta f,\ldots,F_s/2-\Delta f$ |
| $N/2$ | Nyquist bin: $+F_s/2$ 또는 $-F_s/2$로 같은 샘플 |
| $N/2+1,\ldots,N-1$ | $-F_s/2+\Delta f,\ldots,-\Delta f$ |

![FFT 결과 배열의 주파수 순서와 fftshift 후 순서](posts/2026-12-05-fft-basics/bin-order.png)

*예시: $F_s=8$ Hz, $N=8$이므로 bin 간격은 1 Hz다. 숫자는 각 위치의 주파수다. Nyquist 위치의 +4 Hz와 −4 Hz는 같은 샘플이며 `fftshift` 축에서는 −4 Hz로 표시했다.*

따라서 `fftshift`로 배열을 재배치하면 짝수 $N$에 대해 $-F_s/2$부터 $F_s/2-\Delta f$까지 순서대로 그릴 수 있다. 홀수 $N$에는 정확한 Nyquist bin이 없다. 아래 예제의 `floor`, `ceil`을 이용한 축은 두 경우 모두 동작한다.

**실수 신호**는 $X[N-k]=X[k]^*$인 켤레 대칭을 갖는다. 양쪽의 크기가 같으므로 양의 쪽만 표시하는 single-sided spectrum이 유용하다. 이때 양의 쪽만으로 원래 cosine의 진폭을 표현하려면 짝이 있는 bin의 크기를 2배 한다. DC와 짝수 길이의 Nyquist bin은 두 배로 하지 않는다. 이 규칙은 진폭 스펙트럼에 대한 것이며, power나 PSD의 정규화는 목적에 맞게 따로 해야 한다.

반면 **복소 I/Q 데이터**는 일반적으로 켤레 대칭이 없다. 음의 주파수에 별도의 정보가 있으므로 무조건 반을 버리면 안 된다. 실수 신호라도 phase나 양쪽 스펙트럼을 살필 때는 전체를 유지하면 된다.

## 5. 어디까지 볼 수 있고, 얼마나 촘촘할까?

서로 구별되는 한 주파수 구간의 폭은 $F_s$다. 보통 $-F_s/2$부터 $F_s/2$ 미만으로 표시하며, 실수 신호의 단측 표시에서는 0부터 $F_s/2$까지 본다. $F_s/2$를 Nyquist frequency라고 한다. 일반적인 실수 저역통과 신호를 aliasing 없이 샘플링하려면 신호의 최고 주파수가 $F_s/2$보다 작도록 하고, 샘플링 전에 해당 범위 밖 성분을 anti-alias filter로 억제해야 한다. Nyquist 경계는 특수한 경우라 여유를 두는 것이 좋다.

Aliasing은 서로 다른 연속 시간 주파수가 같은 샘플로 보이는 현상이다. 예를 들어 $F_s=1000$ Hz에서 700 Hz 실수 cosine은 300 Hz cosine과 샘플이 같다. 이미 겹쳐 저장된 성분은 FFT만으로 원래 주파수를 구분할 수 없다.

![300 Hz와 700 Hz 신호가 1000 Hz 샘플링에서 같은 점을 지나는 모습](posts/2026-12-05-fft-basics/aliasing.png)

*실선은 서로 다른 연속 시간 파형이고 검은 점은 측정된 샘플이다. 두 파형은 모든 샘플 시각에서 같은 값을 갖는다.*

| 바꾸는 것 | 결과 |
| --- | --- |
| $F_s$ 증가, $N$ 고정 | 표시 가능한 주파수 범위가 넓어지지만 bin 간격 $F_s/N$도 커진다. 같은 $L=N$이면 관측 시간은 짧아진다. |
| 실제 샘플 수 $L=N$ 증가, $F_s$ 고정 | 관측 시간이 길어지고 bin 간격이 좁아진다. 범위는 그대로다. |
| 같은 $L$에 0을 채워 $N$만 증가 | FFT 격자가 촘촘해진다. 새로운 관측 정보가 생기지는 않는다. |

$N=L$이면 $\Delta f=F_s/L=1/T$다. 이 bin 간격은 주파수축의 눈금 간격이다. **가까운 두 신호를 실제로 분리할 수 있는 능력**은 관측 시간뿐 아니라 window의 main lobe 폭, 신호의 상대 크기와 잡음에도 좌우되므로 bin 간격과 항상 같지 않다.

예를 들어 $F_s=1000$ Hz, $L=1000$이면 관측 길이는 1초, $N=1000$일 때 간격은 1 Hz다. 0을 덧붙여 $N=4000$으로 FFT를 하면 간격은 0.25 Hz가 되지만 관측은 여전히 1초다. 스펙트럼 곡선을 더 촘촘히 평가해 peak 위치를 살피기에는 좋지만, 4초를 실제로 측정한 것과 같은 분리 능력이 생기는 것은 아니다. `fft(x,N)`에서 $N<L$이면 MATLAB은 입력을 $N$개로 잘라 계산한다.

![같은 관측에서 zero padding 전후의 FFT 주파수 격자](posts/2026-12-05-fft-basics/zero-padding.png)

*실제 데이터는 모두 같은 128개다. 회색 곡선은 같은 유한 데이터의 스펙트럼을 촘촘히 계산한 것이고, 점은 $N=128$과 $N=512$에서의 FFT 결과다. 0을 채우면 곡선 위의 표본이 늘어난다.*

## 6. Window와 spectral leakage

실제 데이터는 유한한 길이로 잘려 있다. 아무 window도 지정하지 않는 것은 관측 구간 안의 가중치가 전부 1인 rectangular window를 적용한 것과 같다. 주파수가 bin에 정확히 맞지 않으면 유한 길이로 자른 영향이 여러 bin에 퍼져 보인다. 이를 spectral leakage라고 한다. DFT가 관측 구간을 반복한다고 생각하면 양 끝의 불연속으로 직관을 얻을 수 있지만, 본질은 유한한 window를 곱하면서 주파수 스펙트럼이 퍼지는 것이다.

이를 식으로 보면 window를 곱한 시간 신호의 Fourier transform은 원래 스펙트럼과 window 스펙트럼의 convolution이다. 주파수가 한 점에만 있는 이상적인 성분도 window의 모양에 따라 주변으로 퍼진다. Rectangular window도 window이므로 leakage가 없는 특별한 처리가 아니다. 다만 특정 주파수가 정확히 bin에 맞는 경우, 다른 정수 bin에서 우연히 0이 될 수 있다.

![rectangular와 Hann window 및 각 window의 leakage 비교](posts/2026-12-05-fft-basics/window-leakage.png)

*128개 샘플, $F_s=128$ Hz, 20.4 Hz 실수 cosine을 사용했다. 오른쪽은 같은 데이터를 zero padding해 촘촘히 표시한 진폭의 dB 값이다. Hann은 멀리 떨어진 sidelobe를 낮추지만 main lobe가 넓어진다.*

Hann window는 양 끝에 갈수록 가중치를 부드럽게 줄여 먼 sidelobe를 낮춘다. 대신 peak 주변의 main lobe가 넓어지므로 가까운 두 성분을 구별하는 데 불리할 수 있다. 어떤 window가 좋은지는 강한 신호 근처의 약한 신호를 찾는지, 가까운 두 신호를 분리하는지 등에 따라 다르다.

$$
x_w[n]=x[n]w[n],\qquad X_w[k]=\operatorname{FFT}\{x_w[n]\}
$$

window는 진폭도 줄인다. 아래 예제는 window의 합 $\sum_n w[n]$으로 나누어 coherent gain을 보정한다. bin에 정확히 놓이고 다른 성분과 충분히 떨어진 실수 cosine의 진폭을 읽기 위한 방법이다. bin 사이의 주파수, 서로 겹치는 성분, 잡음의 PSD에는 별도의 추정과 정규화가 필요하다. Zero padding은 **window를 적용한 후** 수행한다.

## 7. Carrier frequency는 샘플링 주파수와 무엇이 다를까?

Carrier frequency $f_c$는 정보를 실어 보내기 위해 사용하는 반송파의 중심 주파수다. $F_s$는 측정하거나 저장하는 속도이므로 역할이 완전히 다르다. 예를 들어 10 GHz 반송파 주변의 신호를 수신기에서 10 GHz 기준 신호와 혼합한 뒤 저역통과시키면, 중심 주파수에서의 차이를 나타내는 baseband I/Q를 얻을 수 있다. 이때 복소 baseband의 +2 kHz는 선택한 혼합 부호 규약에서 반송파보다 2 kHz 높은 성분을 뜻한다.

반송파가 10 GHz라고 해서 baseband 데이터를 반드시 초당 200억 개 이상 샘플링해야 하는 것은 아니다. 변환 후 **남아 있는 대역폭**과 사용한 실수/복소 샘플링 방식이 필요한 샘플링 속도를 결정한다. 반대로 원래의 실수 RF 파형을 일반적인 저역통과 방식으로 직접 샘플링한다면 최고 주파수에 맞는 높은 샘플링 속도가 필요하다. 특수한 bandpass sampling도 가능하지만 대역 배치와 aliasing을 따져야 한다.

레이더에서는 $f_c$가 파장 $\lambda=c/f_c$와 속도–Doppler 변환에 영향을 준다. 한편 Doppler FFT의 축은 **그 FFT에 넣은 샘플들의 시간 간격**으로 정한다. 예를 들어 chirp마다 하나씩 얻은 값을 FFT한다면 $F_s$는 ADC의 빠른 샘플링 속도가 아니라 chirp 반복 주파수다. 신호 처리 단계마다 무엇을 한 샘플로 보는지 확인하자.

## 8. 식을 쓸 때 확인할 가정

- 시간 샘플은 **일정한 간격**으로 측정했다. 간격이 불규칙하면 위 FFT 주파수축을 그대로 적용할 수 없다.
- $F_s$는 분석하려는 시간축의 샘플 속도다. ADC 샘플과 chirp별 샘플처럼 서로 다른 축을 혼동하지 않는다.
- 단측 진폭의 두 배 보정은 **실수 입력의 켤레 대칭**과 지정한 FFT 정규화에 근거한다. 복소 I/Q에는 그대로 적용하지 않는다.
- $F_s/N$은 FFT가 평가하는 **격자 간격**이다. 실제 데이터 길이와 window가 제한하는 분리 능력과 구분한다.
- 한 구간에서 고정된 주파수를 찾는 설명이다. 시간에 따라 주파수가 빠르게 변하면 FFT 하나는 전체 구간을 요약한다. 시간에 따른 변화는 구간을 나누는 STFT나 spectrogram으로 살펴볼 수 있다.

## 9. MATLAB에서 직접 확인하기

다음 코드는 실수 신호의 단측 진폭과 복소 신호에도 쓸 수 있는 양측 스펙트럼을 함께 그린다. Signal Processing Toolbox 없이 실행되도록 Hann window를 직접 만들었다. $L$을 늘리거나 $N$을 바꿔 결과를 비교해 보자.

```matlab
Fs = 1000;                  % 시간 샘플링 주파수 (Hz)
L = 1000;                   % 실제 샘플 수
N = 4000;                   % FFT 길이: L보다 크면 zero padding
n = (0:L-1).';
t = n/Fs;
x = 2*cos(2*pi*50*t) + 0.5*cos(2*pi*120*t);

% Periodic Hann window. 여기서는 L > 1, N >= L.
w = 0.5 - 0.5*cos(2*pi*n/L);
X = fft(x.*w, N);            % window 먼저, 그다음 zero padding

% 실수 입력의 single-sided amplitude spectrum
A = abs(X)/sum(w);
K = floor(N/2);
A1 = A(1:K+1);
if mod(N,2) == 0
    A1(2:end-1) = 2*A1(2:end-1); % DC와 Nyquist 제외
else
    A1(2:end) = 2*A1(2:end);     % 홀수 N에는 Nyquist bin 없음
end
f1 = (0:K)*Fs/N;

% 양측 축: 짝수와 홀수 N 모두 사용 가능
f2 = (-floor(N/2):ceil(N/2)-1)*Fs/N;
A2 = fftshift(A);

figure;
subplot(2,1,1);
plot(f1, A1); grid on; xlim([0 160]);
xlabel('Frequency (Hz)'); ylabel('Amplitude');
title('Single-sided amplitude (real signal)');
subplot(2,1,2);
plot(f2, A2); grid on; xlim([-160 160]);
xlabel('Frequency (Hz)'); ylabel('Magnitude');
title('Two-sided spectrum');
```

단측 그래프의 peak는 50 Hz에서 약 2, 120 Hz에서 약 0.5다. 양측 그래프에서는 각각 양과 음의 주파수에 나뉘어 나타난다. `xlim`은 표시 범위만 바꾸며 데이터나 FFT의 측정 가능 범위를 바꾸지 않는다. `abs`를 취하면 phase는 보이지 않으므로 phase가 필요하면 원래 복소수 `X`에서 `angle(X)`를 확인한다. 신호가 거의 없는 bin의 phase는 해석에 주의하자.

## 참고 자료

- [MathWorks, fft](https://www.mathworks.com/help/matlab/ref/fft.html) — FFT 순서와 단측·양측 스펙트럼
- [MathWorks, Amplitude Estimation and Zero Padding](https://www.mathworks.com/help/signal/ug/amplitude-estimation-and-zero-padding.html) — zero padding과 진폭 추정
- [MathWorks, Spectrum Computation in Signal Analyzer](https://www.mathworks.com/help/signal/ug/spectrum-computation-in-signal-analyzer.html) — window와 leakage의 절충
- [그림 생성 코드](posts/2026-12-05-fft-basics/plot.py) — 합성 데이터와 시각화 설정
- [FM 레이더의 Doppler 추정](post.html?p=2026-12-05-fm-doppler) — phase 변화와 Doppler FFT의 연결
