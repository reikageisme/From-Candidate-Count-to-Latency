%% apa7num.bst — style BibTeX nhỏ cho bài này: danh mục ĐÁNH SỐ [n], nội dung từng mục theo APA 7.
%% Mỗi mục trong references.bib có trường `apa` (chuỗi APA 7 đã chuẩn hoá, sinh bởi paper_vi/tables/make_refs.py)
%% và `sortkey` (thứ tự theo vần tác giả rồi năm, như APA 7). Style chỉ sắp xếp và in, không tự định dạng lại.
%% Dùng: \usepackage[numbers,sort&compress]{natbib} + \bibliographystyle{apa7num} + \bibliography{references}

ENTRY { apa sortkey } {} {}

FUNCTION {output.entry}
{ newline$
  "\bibitem{" cite$ * "}" * write$ newline$
  apa empty$
    { "[apa7num: missing apa field for " cite$ * "]" * write$ }
    { apa write$ }
  if$
  newline$
}

FUNCTION {article} { output.entry }
FUNCTION {inproceedings} { output.entry }
FUNCTION {misc} { output.entry }
FUNCTION {default.type} { output.entry }

READ

FUNCTION {presort}
{ sortkey empty$ { cite$ } { sortkey } if$
  'sort.key$ :=
}

ITERATE {presort}

SORT

FUNCTION {begin.bib}
{ "\begin{thebibliography}{99}" write$ newline$ }

EXECUTE {begin.bib}

ITERATE {call.type$}

FUNCTION {end.bib}
{ newline$ "\end{thebibliography}" write$ newline$ }

EXECUTE {end.bib}
