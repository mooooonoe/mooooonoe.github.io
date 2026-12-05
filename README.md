# mooooonoe 블로그

별도 빌드 없이 GitHub Pages에서 제공하는 정적 사이트입니다. 홈은 `index.html`, 스타일은 `style.css`, 글 목록은 `blog/posts.json`, 글은 `blog/posts/*.md`에 있습니다. 글에 쓰는 그림과 코드는 `blog/posts/<글 식별자>/`에 함께 둡니다.

## 로컬 미리보기와 게시

저장소 폴더에서 `python3 -m http.server 4000 --bind 127.0.0.1`을 실행한 뒤 <http://127.0.0.1:4000/>에 접속합니다. 변경을 미리 확인하고 완성되었다고 승인한 후에만 커밋하고 푸시합니다. Ctrl+C로 서버를 종료할 수 있습니다. 로컬 서버는 Markdown과 글 목록을 브라우저가 읽는 데 필요합니다.

## 글 쓰기

`python3 blog/new.py 레이더 "제목"`을 실행하면 글 파일, 그림용 폴더와 목록 항목이 만들어집니다. Markdown으로 작성하고 본문 중 수식은 `$인라인 수식$` 또는 `$$독립 수식$$` 형식의 LaTeX로 작성합니다. Markdown과 KaTeX 렌더링에는 인터넷 연결이 필요합니다. 그림은 `posts/<글 식별자>/파일명.png`로 참조합니다.
