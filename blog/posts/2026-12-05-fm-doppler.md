수신한 시계열에서 내가 송신한 FM 신호를 찾고, 그 반사파의 delay와 Doppler를 추정하려면 어떤 처리가 필요할까? 이 글에서는 **알고 있는 송신 reference와 복소 IQ 수신 데이터**를 입력으로 놓고 처리 구조를 비교한다. 특정 장비 데이터가 아니라 합성 예제로 설명한다.

먼저 구분할 점이 있다. **Matched-filter peak의 시간 지연은 주로 거리 정보다.** 한 번의 delay 값만으로 Doppler를 유일하게 정할 수는 없다. Doppler는 반사파의 frequency shift, 반복 관측의 phase 변화, 또는 특별히 설계한 복수 파형의 peak 차이 등 추가 정보를 이용해 추정한다.

## 예제 데이터: 반복 LFM pulse와 IQ 수신 신호

아래는 예제로 정한 수치다. 실제 레이더 사양을 뜻하지 않는다.

| 항목 | 합성 예제 |
|---|---|
| 송신 | 동일한 complex LFM pulse 32개, pulse당 256 samples |
| 샘플링 | 16,384 Hz, PRI당 512 samples, PRF 32 Hz |
| 신호 | LFM 대역폭 3,500 Hz, pulse 길이 15.625 ms |
| 표적 | delay 72 samples = 4.3945 ms, Doppler +7 Hz |
| 잡음 | complex Gaussian noise; 고정 random seed |

여기서 PRI는 pulse 시작 사이의 간격, PRF는 그 역수다. 예제는 pulse 간 송수신 phase가 유지되는 **coherent** 시스템이며, 모든 반사파가 해당 PRI 안에 들어오도록 만들었다. $+7$ Hz는 코드에서 지정한 복소 신호의 frequency shift 부호다.

![송신 LFM pulse와 한 PRI에서 수신된 echo의 실수부](posts/2026-12-05-fm-doppler/01-input.png)

*위: 송신 reference의 실수부. 아래: 수신 IQ의 실수부와 echo가 들어간 구간. 실제로는 음영 구간의 위치를 미리 모른다고 가정한다.*

## 출발점: matched filter로 delay 찾기

송신 complex reference를 $x[n]$, 수신 IQ를 $y[n]$이라 하자. 가장 단순한 delay 후보 $d$의 상관값은 아래와 같다.

$$
r[d]=\sum_n y[n]x^*[n-d]
$$

수신 신호를 reference의 complex conjugate와 겹쳐 더한다. 닮은 구간에서 $|r[d]|$가 커지고, peak의 lag가 delay 후보가 된다. 실제 구현은 reference를 complex conjugate하고 시간 역순으로 뒤집어 convolution해도 된다. 긴 데이터는 충분한 zero-padding을 둔 FFT convolution이나 overlap-save로 계산할 수 있다. **순환 convolution을 선형 correlation으로 착각하면 경계에서 잘못된 peak가 생긴다.**

송수신기가 같은 위치이고 delay가 왕복 전파 시간이라면 거리 $R$은 다음과 같다. 장비의 송수신 지연과 시간 기준은 별도로 보정해야 한다.

$$
R=\frac{c\tau}{2},\qquad \tau=\frac{d}{f_s}
$$

![한 pulse의 matched filter 출력과 같은 delay bin의 pulse 간 phase](posts/2026-12-05-fm-doppler/02-compression-phase.png)

*왼쪽: 첫 PRI의 correlation 크기. 오른쪽: 표적 delay bin에서 얻은 complex correlation 값의 phase를 pulse 순서대로 펼친 결과. 오른쪽을 구하려면 크기만 남기지 않고 complex 출력을 보관해야 한다.*

이 단계의 peak가 항상 정확한 delay는 아니다. 특히 LFM에서는 Doppler가 있으면 zero-Doppler matched filter의 peak 위치가 이동할 수 있다. 이를 아래에서 따로 다룬다.

## 방식 1: pulse compression + slow-time FFT

반복 pulse가 **같은 waveform을 coherent하게 송신**하고, 표적이 관측 중 한 range bin 부근에 머문다면 가장 먼저 시도할 구조다.

1. 각 PRI를 나누고 각 구간에 송신 reference의 matched filter를 적용한다.
2. 결과를 `range bin × pulse index` 배열로 모은다. 이때 complex 값을 유지한다.
3. 각 range bin에서 pulse index 방향으로 FFT한다. 이 축을 slow time이라고 부른다.
4. 만들어진 delay–Doppler map에서 검출하고 peak의 좌표를 읽는다.

표적 delay bin의 complex 응답을 $z[p]$라 하면, 일정 Doppler 가정에서 pulse 간 위상 변화는 다음과 같다.

$$
z[p]\approx A e^{j2\pi f_D pT_r},\qquad
\Delta\phi=2\pi f_D T_r
$$

여기서 $T_r$은 PRI다. Slow-time FFT는 이 phase 진행을 주파수별로 비교한다. 예제에서는 32개 pulse, PRF 32 Hz이므로 zero-padding 없는 FFT bin 간격은 1 Hz이고, 복소 slow-time 데이터의 기본 비모호 Doppler 범위는 −16 Hz 이상 +16 Hz 미만이다.

![합성 데이터에 matched filter와 slow-time FFT를 적용한 delay-Doppler map](posts/2026-12-05-fm-doppler/03-range-doppler.png)

*색은 map 최대값 대비 magnitude의 dB 값이다. 흰 십자는 입력한 delay와 Doppler다. 노이즈와 reference mismatch에 따라 peak와 주변 응답은 달라진다.*

장점은 range compression을 pulse당 한 번 수행하고 Doppler를 FFT로 계산하므로 반복 pulse에 효율적이라는 점이다. 약점은 coherent phase가 필요하고, PRF에 따른 Doppler aliasing과 관측 중 range migration에 민감하다는 점이다. 또한 pulse 안에서 Doppler가 만드는 mismatch와 LFM coupling은 별도 확인이 필요하다. 일반적인 batched range–Doppler 구조와 그 가정은 [Bok 등의 연구](https://www.mdpi.com/1424-8220/21/7/2492)에서 볼 수 있다. 이 논문의 실측 데이터는 양상태 수동 레이더이므로 본문의 단일 위치 능동 레이더와 기하가 다르다.

## 방식 2: Doppler 보상 matched-filter bank / 2D correlation

반복 pulse가 없거나 한 pulse 안의 Doppler mismatch를 직접 다루고 싶다면, delay와 Doppler를 둘 다 후보로 놓는다. 각 Doppler 후보 $\nu$에 대해 수신 신호를 반대 방향으로 주파수 이동시킨 다음 reference와 correlation한다.

$$
C[d,\nu]=\sum_n y[n]x^*[n-d]e^{-j2\pi\nu n/f_s}
$$

각 Doppler 후보에 대한 correlation 결과를 쌓으면 delay–Doppler map이 된다. 같은 식을 delay마다 고정하고 시간 방향 FFT로 계산할 수도 있다. 계산 순서는 달라도 정의한 grid와 경계 조건이 같으면 같은 상관값을 구하는 방법이다. 후보 Doppler를 보상하므로 zero-Doppler filter보다 mismatch를 직접 제어할 수 있지만, **후보 수가 많을수록 연산과 메모리가 늘어난다.** FFT 기반 correlation과 coarse-to-fine 탐색으로 줄일 수 있다. [Purdue의 radar 강의](https://engineering.purdue.edu/~mrb/resources/LecturesF/Session_29RevA.pdf)는 이 filter bank를 delay–Doppler grid로 설명한다.

단일 pulse에서 Doppler를 추정할 수 있다고 해서 언제나 정밀한 것은 아니다. 관측 시간이 짧으면 Doppler 방향 분해능이 나빠지고, waveform의 ambiguity function에 따라 서로 다른 delay–Doppler 조합의 응답이 비슷할 수 있다. 반복 pulse를 쓸 수 있다면 훨씬 긴 coherent observation을 확보할 수 있다.

## 방식 3: LFM up/down pulse의 peak 차이

송신 파형을 설계할 수 있다면 같은 크기, 반대 부호의 slope를 가진 up-chirp와 down-chirp를 사용해 볼 수 있다. 각각 matched filtering하면 Doppler에 의한 peak shift가 반대 방향으로 나타난다. 두 결과의 평균과 차이를 이용해 delay와 Doppler를 분리하는 구조다. 실제로 이 원리를 사용하는 [dual-chirp 처리 연구](https://cdn.knmi.nl/system/data_center_publications/files/000/069/548/original/dopscat_final_report.pdf?1495621859=)가 있다.

아래 그림은 한 방향 LFM pulse에 **Doppler 보상 없이** matched filter를 적용한 예다. 우리 코드의 신호·correlation 부호 규약에서 slope를 $k$라 하면 peak의 delay 오차는 작은 mismatch에서 대략 다음과 같다.

$$
\Delta\tau_{\rm peak}\approx-\frac{f_D}{k}
$$

![Doppler에 따라 zero-Doppler matched filter의 delay peak가 이동하는 그래프](posts/2026-12-05-fm-doppler/04-coupling.png)

*같은 reference와 delay를 사용하고 Doppler만 바꾼 합성 예제. 점은 샘플 단위로 읽은 peak, 점선은 근사식이다. 계단 모양은 delay 샘플 간격 때문이다.*

Up/down 방식은 **서로 다른 두 송신 파형**이 필요하며, 두 pulse 사이 표적 상태가 크게 변하지 않고 같은 표적의 두 peak를 올바르게 짝지을 수 있어야 한다. 여러 표적이 겹치거나 interference가 있으면 짝짓기가 어려워진다. 따라서 이미 기록된 단일 up-chirp 데이터에 임의로 적용할 수 없다.

## 방식 4: dechirp / stretch processing

LFM의 수신 신호에 송신 chirp의 conjugate를 곱하면 주파수가 더 낮은 beat signal을 만들 수 있다. 이후 FFT로 beat frequency를 구한다. 하드웨어와 처리 조건에 따라 처리 대역폭과 데이터량을 줄이기 쉬워 FMCW나 LFM 시스템에서 많이 쓴다. 다만 beat frequency에는 delay와 Doppler가 모두 포함되므로, **단일 slope의 beat 하나만으로 두 값을 일반적으로 분리할 수 없다.** 여러 chirp의 slow-time phase 또는 up/down slope 등의 추가 정보가 필요하다.

[Stretch processing 입문: chirp의 지연을 주파수로 변환하기](post.html?p=2026-12-05-stretch-processing)에서 conjugate를 곱하는 이유와 beat frequency의 유도를 자세히 살펴본다.

Stretch processing과 matched filtering의 SNR은 수신 구조, 유효 대역폭, 잡음과 필터 설정에 따라 비교해야 한다. 조건을 명시하지 않은 채 어느 쪽이 항상 우월하다고 할 수 없다. 구현 차이와 SNR을 비교한 사례로 [Movafagh 등의 논문](https://arxiv.org/abs/2111.00613)을 참고할 수 있다.

## 어느 구조를 먼저 써볼까

| 구조 | 필요한 데이터·조건 | 장점 | 확인할 점 |
|---|---|---|---|
| Matched filter + slow-time FFT | 반복 waveform, pulse 간 coherent complex IQ | 효율적인 range–Doppler map | PRF aliasing, phase 안정성, range migration, pulse 내 mismatch |
| Doppler filter bank / 2D correlation | 송신 reference와 complex 수신 데이터 | delay와 Doppler 가설을 직접 탐색 | 연산량, waveform ambiguity, 관측 시간과 grid |
| Up/down LFM peak 비교 | 대응하는 두 slope의 송신과 수신 | peak 이동으로 두 값 분리 | 여러 표적의 peak 짝짓기, pulse 사이 이동 |
| Dechirp / stretch | 적절한 LFM reference와 수신 구조 | 저주파 beat 처리에 적합 | 한 slope에서 delay–Doppler 결합, 필터·대역 제한 |

**반복 pulse의 complex IQ와 정확한 송신 reference가 있다면 방식 1을 기준선으로 시작**하는 것이 실용적이다. 그 결과를 작은 구간에서 방식 2와 비교하면 Doppler mismatch나 구현 오류를 확인하기 좋다. 이는 예제에 대한 출발점이지, waveform·PRF·표적 속도·계산 예산을 모르는 상태에서 정한 보편적인 최적해는 아니다.

## 직접 실행해 보기

- [MATLAB 예제 코드](posts/2026-12-05-fm-doppler/demo_pulse_doppler.m): 합성 IQ 생성 → correlation → slow-time FFT. 기본 MATLAB 함수 사용.
- [Python 그림 생성 코드](posts/2026-12-05-fm-doppler/processing_demo.py): 위 네 그림과 coupling 실험 재생성.

MATLAB 코드의 핵심은 `conv(y, conj(flipud(ref)))`의 **zero-lag 인덱스**, PRI 경계, 그리고 FFT가 적용되는 축이다. 예제에서는 첫 번째 축이 delay, 두 번째 축이 pulse index다. 실제 데이터에 적용할 때는 reference와 수신기의 샘플링 주파수, carrier/downconversion 기준, 송신 trigger 지연, pulse마다 phase가 유지되는지 확인해야 한다.

Python 합성 실험의 입력은 delay 4.3945 ms와 Doppler +7 Hz다. 그림과 수치는 특정 실제 레이더의 성능이나 서로 다른 알고리즘의 공정한 benchmark가 아니다. MATLAB 코드는 이 환경에서 MATLAB을 실행할 수 없어 아직 실행 검증하지 못했다.

## 참고 문헌

- [Bok 외, Effects of Movement for High Time-Bandwidths in Batched Pulse Compression Range-Doppler Radar](https://www.mdpi.com/1424-8220/21/7/2492) — pulse compression과 slow-time 처리의 가정 및 이동 영향.
- [Purdue ECE 678, Cross-Ambiguity Functions](https://engineering.purdue.edu/~mrb/resources/LecturesF/Session_29RevA.pdf) — delay–Doppler grid와 matched-filter bank.
- [DopSCAT final report, Dual-chirp Doppler estimation](https://cdn.knmi.nl/system/data_center_publications/files/000/069/548/original/dopscat_final_report.pdf?1495621859=) — up/down chirp와 range-compressed peak의 활용.
- [Movafagh 외, A Matched-filter based method in the Synthetic Aperture Radar Images Using FMCW radar](https://arxiv.org/abs/2111.00613) — stretch processing과 matched filtering의 구현·SNR 비교.
- [MathWorks, Radar Pulse Compression](https://www.mathworks.com/help/signal/ug/radar-pulse-compression.html) — correlation과 pulse data cube의 MATLAB 설명.
