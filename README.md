# 우즈베키스탄 중앙은행 공식 환율

매일 타슈켄트 00시 12분(한국 04시 12분)에 [중앙은행](https://cbu.uz/ru/arkhiv-kursov-valyut/veb-masteram/)의 USD, KRW, EUR, JPY 고시를 수집합니다. 연결에 실패하면 [우즈베키스탄 관세청의 공식 환율표](https://notarif.customs.uz/notarif/)에 게시된 같은 날 고시만 읽습니다.

[daily.json](daily.json)의 date는 조회 기준일, Date는 실제 적용 고시일입니다. Rate는 Nominal 단위당 우즈베키스탄 숨 금액입니다. sources에 실제 사용한 경로를 표시합니다. 네 통화가 모두 유효해야 게시하며 수집 실패 시 직전 파일을 유지합니다.
