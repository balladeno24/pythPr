import sympy as sp

def inclined_plane_derivation(prll_forces, norm_forces):
    # -------------------------------------------------
    # Symbols and functions
    # -------------------------------------------------
    t = sp.symbols('t', real=True)

    s = sp.Function('s')(t)
    v = sp.diff(s, t)
    a = sp.diff(v, t)

    m, g, theta = sp.symbols('m g theta', positive=True, real=True)
    mu, N = sp.symbols('mu N', real=True)

    # -------------------------------------------------
    # Gravity components
    # -------------------------------------------------
    F_g_prll = m * g * sp.sin(theta)
    F_g_norm = m * g * sp.cos(theta)

    # -------------------------------------------------
    # Create symbolic force placeholders
    # -------------------------------------------------
    F_prll_syms = sp.symbols(f'F_p0:{len(prll_forces)}')
    F_norm_syms = sp.symbols(f'F_n0:{len(norm_forces)}')

    # -------------------------------------------------
    # Symbolic force sums
    # -------------------------------------------------
    sum_prll = F_g_prll + sum(F_prll_syms)
    sum_norm = F_g_norm + sum(F_norm_syms) - N

    print("\n--- SYMBOLIC FORCE SUMS ---")
    print("Parallel:")
    sp.pprint(sum_prll)

    print("\nNormal:")
    sp.pprint(sum_norm)

    nm_prll_e = sp.Add(*[sp.Float(f) for f in prll_forces], evaluate=False)
    nm_norm_e = sp.Add(*[sp.Float(f) for f in norm_forces], evaluate=False)

    sum_prll_numeric_expanded = sp.Add(F_g_prll, nm_prll_e, evaluate=False)
    sum_norm_numeric_expanded = sp.Add(F_g_norm, nm_norm_e, - N, evaluate=False)

    sp.pprint(sum_prll_numeric_expanded)
    sp.pprint(sum_norm_numeric_expanded)

    prll_nm_eq = sp.Eq(sum_prll_numeric_expanded, m * a)
    norm_nm_eq = sp.Eq(sum_prll_numeric_expanded, 0)

    sp.pprint(prll_nm_eq)
    sp.pprint(norm_nm_eq)

    # -------------------------------------------------
    # Newton's laws
    # -------------------------------------------------
    prll_eq = sp.Eq(sum_prll, m * a)
    norm_eq = sp.Eq(sum_norm, 0)

    print("\n--- NEWTON'S LAWS ---")
    sp.pprint(prll_eq)
    sp.pprint(norm_eq)

    # -------------------------------------------------
    # Substitute numerical force values
    # -------------------------------------------------
    subs_prll = dict(zip(F_prll_syms, prll_forces))
    subs_norm = dict(zip(F_norm_syms, norm_forces))

    sum_prll_sub = sum_prll.subs(subs_prll)
    sum_norm_sub = sum_norm.subs(subs_norm)

    print("\n--- AFTER SUBSTITUTING CONSTANTS ---")
    print("Parallel:")
    sp.pprint(sum_prll_sub)

    print("\nNormal:")
    sp.pprint(sum_norm_sub)

    # -------------------------------------------------
    # Final equations with constants combined
    # -------------------------------------------------
    prll_eq_final = sp.Eq(sum_prll_sub, m * a)
    norm_eq_final = sp.Eq(sum_norm_sub, 0)

    print("\n--- FINAL EQUATIONS ---")
    sp.pprint(prll_eq_final)
    sp.pprint(norm_eq_final)

    acc_expr = sp.solve(prll_eq_final, a)[0]

    acc_final = sp.Eq(acc_expr, a)

    sp.pprint(acc_final)

    sep_vrbls(
        acc_expr, 
        sp.Function('v')(t), 
        sp.symbols('v0'),
          sp.Function('v')(t), 
          t,
            0,
              t)

    return prll_eq_final, norm_eq_final

def sep_vrbls(acc_expr, v_var, low1, high1, t_var, low2, high2):
    t = sp.symbols('t', real=True)
    v = sp.Function('v')(t)

    ode = sp.Eq(sp.diff(v, t), acc_expr)
    sp.pprint(ode)

    dv = sp.Symbol('dv')
    dt = sp.Symbol('dt')

    separated = sp.Eq(dv, acc_expr * dt)

    sp.pprint(separated)
    v_sym = sp.symbols('v')

    integral_form = sp.Eq(
        sp.Integral(1, (v_sym, low1, high1)),
        sp.Integral(acc_expr, (t_var, low2, high2))
    )
    
    sp.pprint(integral_form)

    lhs = sp.integrate(1, (v_sym, low1, high1))
    rhs = sp.integrate(acc_expr, (t_var, low2, high2))

    result = sp.Eq(lhs, rhs)

    sp.pprint(result)

    v_sol = sp.solve(result, high1)[0]

    final_v_eq = sp.Eq(high1, v_sol)

    sp.pprint(final_v_eq)

inclined_plane_derivation([2.0, -1.1, 5.0], [-5.0, 4.0])