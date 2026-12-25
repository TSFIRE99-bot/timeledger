# Path from here to an R Journal submission

Done: public repository, CRAN release 0.1.0 (2026-12-14), Zenodo archive
(all-versions DOI 10.5281/zenodo.24489065).

## 1. Find outside users (now to March 2027)

1. Ask at least one R user to do `exercise/README.md`, and run the session as
   described in `paper/USER_EXERCISE.md`.
2. Contact researchers who evaluate continuous detectors, using
   `paper/OUTREACH_DRAFTS.md`.
3. Open an issue for each sticking point and fix it. Record genuine use only.

## 2. Release 0.1.1 (from about 2027-01-14)

CRAN takes no submissions from 2026-12-22 to 2027-01-07, and it asks for updates
no more than every one to two months. The version number, NEWS and README are
already set to 0.1.1.

1. Add changes that came from user feedback to `timeledger/NEWS.md`.
2. Remove the sentence about the CRAN break from `timeledger/README.md`.
3. Push, check that all workflows pass, and run the build-tarball workflow.
4. Upload the tarball to https://win-builder.r-project.org/upload.aspx and fill
   in `timeledger/cran-comments.md`.
5. Upload it at https://cran.r-project.org/submit.html. The maintainer must click
   the confirmation link that CRAN emails.
6. After acceptance, set the version and date in `CITATION.cff` and publish a
   GitHub release so that Zenodo archives it.

## 3. Submit the article (after 0.1.1 and real outside use)

1. Update the Limitations section, `paper/motivation-letter.md` and
   `paper/CLAIMS.md` with the release history and outside use. Remove
   `draft: true` and set the date.
2. Run the render-article workflow. Check the PDF (20 pages at most, abstract
   250 words at most) and the rjtools checks in its log. Copy the workflow's
   `r_toolkits.csv` into `results/comparators/` and match the package versions in
   `paper/timeledger.bib`, since the workflow installs the newest ones.
3. The author reads the whole article and the code changes, so that the
   statement on generative AI is accurate.
4. Zip the rendered PDF, the article sources, the scripts, the saved results,
   `_Rpackages.txt` and the motivation letter. The form has trouble above 10 MB.
5. Submit through https://journal.r-project.org/submissions.html.
