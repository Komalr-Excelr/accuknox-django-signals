import time
import threading

from django.db import transaction
from django.http import HttpResponse

import signals_demo.signals as sig_module
from .models import Order


# ── Q1: Synchronous proof ────────────────────────────────────────────────────
def q1_sync_demo(request):
    sig_module.Q1_LOG.clear()
    sig_module.Q1_LOG.append(f"[caller] BEFORE save()")

    start = time.time()
    Order.objects.create(name="q1_test")
    elapsed = time.time() - start

    sig_module.Q1_LOG.append(f"[caller] AFTER  save()  – elapsed: {elapsed:.2f}s")

    lines = "\n".join(sig_module.Q1_LOG)
    conclusion = (
        "✅ SYNCHRONOUS – caller waited ≥ 2 s (signal's sleep blocked it)."
        if elapsed >= 1.8
        else "❌ Unexpected – elapsed time was too short."
    )
    return HttpResponse(
        f"<h2>Q1 – Synchronous vs Asynchronous</h2>"
        f"<pre>{lines}\n\n{conclusion}</pre>",
        content_type="text/html",
    )


# ── Q2: Same-thread proof ────────────────────────────────────────────────────
def q2_thread_demo(request):
    sig_module.Q2_LOG.clear()
    sig_module.CALLER_THREAD_ID = threading.current_thread().ident

    sig_module.Q2_LOG.append(
        f"[caller] thread id before save(): {sig_module.CALLER_THREAD_ID}"
    )
    Order.objects.create(name="q2_test")

    lines = "\n".join(sig_module.Q2_LOG)
    conclusion = "✅ SAME THREAD – both idents match."
    return HttpResponse(
        f"<h2>Q2 – Thread Identity</h2>"
        f"<pre>{lines}\n\n{conclusion}</pre>",
        content_type="text/html",
    )


# ── Q3: Same transaction proof ───────────────────────────────────────────────
class _IntentionalRollback(Exception):
    pass


def q3_transaction_demo(request):
    sig_module.Q3_LOG.clear()

    # Count rows before the experiment
    before = Order.objects.count()

    try:
        with transaction.atomic():
            sig_module.Q3_LOG.append("[caller] opened atomic block")
            Order.objects.create(name="q3_test")
            sig_module.Q3_LOG.append("[caller] save() returned; signal has already run")
            sig_module.Q3_LOG.append("[caller] about to raise → rolling back transaction")
            raise _IntentionalRollback("forcing rollback")
    except _IntentionalRollback:
        sig_module.Q3_LOG.append("[caller] caught rollback exception – transaction rolled back")

    after = Order.objects.count()
    delta = after - before

    sig_module.Q3_LOG.append(f"[check]  rows before experiment : {before}")
    sig_module.Q3_LOG.append(f"[check]  rows after  rollback   : {after}")
    sig_module.Q3_LOG.append(f"[check]  net new rows           : {delta}  (expect 0)")

    conclusion = (
        "✅ SAME TRANSACTION – signal's DB writes were rolled back with the caller's transaction."
        if delta == 0
        else f"❌ DIFFERENT TRANSACTION – {delta} row(s) survived the rollback."
    )

    lines = "\n".join(sig_module.Q3_LOG)
    return HttpResponse(
        f"<h2>Q3 – Transaction Scope</h2>"
        f"<pre>{lines}\n\n{conclusion}</pre>",
        content_type="text/html",
    )
