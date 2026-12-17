T='''(define-generative (more (v type)) (sumof (#:here unit) (#:there v)) #:seal in #:unseal out)
(define-generative (term (v type))
  (sumof (#:var v) (#:lit int) (#:lam (term (more v)))
         (#:app (tupleof (term v) (term v))))
  #:seal fold #:unseal unfold)
(define-type none (sumof))
'''
t('rename and weaken, no spin',T+'''(define-type rename-type
  (poly ((a type) (b type)) (subr pure ((subr pure (a) b) (term a)) (term b))))
(define rename rename-type
  (let ((fold fold) (unfold unfold) (in in) (out out))
  (plambda ((a type) (b type))
    (proj (letrec ((go rename-type
      (lambda (f t)
        (tagcase (unfold t)
          (#:var x (fold (sum #:var (f x))))
          (#:lit i (fold (sum #:lit i)))
          (#:lam body
            (fold (sum #:lam
              (go (lambda (y) (tagcase (out y)
                                (#:here u (in (sum #:here u)))
                                (#:there x (in (sum #:there (f x))))))
                  body))))
          (#:app (g x) (fold (sum #:app (tuple (go f g) (go f x)))))))))
      go) a b))))
(define weaken (poly ((v type)) (subr pure ((term v)) (term (more v))))
  (let ((rename rename) (in in))
    (plambda ((v type)) (lambda (t) (rename (lambda (x) (in (sum #:there x))) t)))))
(weaken (the (term none) (fold (sum #:lit 5))))''')
