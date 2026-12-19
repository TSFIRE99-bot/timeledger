# Independent-user exercise (not yet run)

Status: prepared, not run. Record the results separately from internal
testing, and only after a session has taken place.

The participant follows `exercise/README.md`. This page is for the person
running the session.

## Participant

An R user who has not seen the package or this repository, ideally someone who
evaluates detectors or classifiers in their own work. Note how many years they
have used R and in what field. Leave out their name unless they say you may
use it.

Ask before the session whether you may report what happens in an article.

## During the session

Give the five tasks in order. Do not help for the first ten minutes of a task.
If you do help, write down what you said.

For each task, record:

* the time taken, and whether it was completed without help;
* each point where they got stuck, the help page or error message on screen at
  that moment, and what they tried;
* any result they misread, such as taking answered-time sensitivity for
  full-period sensitivity;
* what they would change, in their own words.

## Expected answers

Computed with timeledger 0.1.0 from CRAN and the files in `exercise/`, using
`event = "(AFIB"` and `unknown = "(unlabelled)"`.

1. Both ledgers cover 86,400 s and `tl_check()` reports `ok` for both.
2. There is no single answer. On answered time the sensitivities are close
   (A 0.998, B 0.992). Over the full period A captures 0.997 of AF time and B
   0.026. B answers 5.5% of the time with a known reference, A 97.4%. A has
   fewer false alarms per answered hour (3.7 against 18.2) and more per known
   hour (3.6 against 1.0).
3. B abstained during 509 minutes of AF. Abstained time is left out of
   answered-time sensitivity and counts as not captured in the full period.
4. B has 24 false alarms. The first, `122:B:a001`, is the interval from
   3777.602 s to 3794.922 s, where the reference rhythm is `(N`.
5. 30,557 s of AF, about 509 minutes, together with 14 eligible episodes.

## After the session

Open one issue per sticking point, change the package or its documentation,
and say in NEWS.md which changes came from user feedback.
