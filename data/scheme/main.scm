;; Author: keyword-rosetta generator
;; keyword rosetta control shell: scheme / main
/*
Graph Decoy: this block comment contains a fake function call.
phantom_decoy_call();
*/
;; decoy: this suite never evaluates and the quit word stays in prose
(import a)
(export probe-branch)
(export probe-io)
(export probe-risk)

;;; Dispatch each probe once.
(define (entry argv)
  (probe-branch argv)
  (probe-io argv)
  (probe-risk argv))

(define (probe-branch flag)
  (if (> flag 0)
      (cond (else 1))
      (case flag)))

(define (probe-io route)
  (read route)
  (write "ok" route)
  (display "done" route))

(define (probe-risk payload)
  (eval payload)
  (exit payload))

