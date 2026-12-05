# 예제 실행

MATLAB에서 `demo.m`을 실행한다. 직접 계산하는 부분은 기본 MATLAB 함수만 사용하고, `spectrogram` 비교에는 Signal Processing Toolbox가 필요하다. 신호는 재현 가능한 난수를 포함한 합성 복소 기저대역 신호다. MATLAB R2025a에서 실행해 직접 계산한 STFT와 `spectrogram`의 결과 및 축이 일치하는 것을 확인했다.

그림을 다시 만들려면 이 폴더에서 `render_figures.m`을 실행한다. `demo.m`을 실행한 뒤 `manual-stft.png`와 `spectrogram.png`를 MATLAB의 `exportgraphics`로 저장한다. 두 번째 그림에는 Signal Processing Toolbox가 필요하다.
