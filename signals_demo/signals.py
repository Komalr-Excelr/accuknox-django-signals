"""
Django Signals – Three proofs.

Q1  Synchronous:   slow_signal_handler sleeps 2 s; the caller blocks.
Q2  Same thread:   thread_check_handler compares thread idents.
Q3  Same txn:      transaction_check_handler logs that it ran; the VIEW
                   wraps save() in an atomic block that is intentionally
                   rolled back, and then checks the DB row count is 0.
"""
import time
import threading

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Order

# ── Q1 ────────────────────────────────────────────────────────────────────
Q1_LOG = []


@receiver(post_save, sender=Order)
def slow_signal_handler(sender, instance, created, **kwargs):
    """Sleeps 2 s to prove the caller is blocked (synchronous execution)."""
    if not created or not instance.name.startswith("q1_"):
        return
    Q1_LOG.append(f"[signal] handler START  – sleeping 2 s  (name={instance.name})")
    time.sleep(2)
    Q1_LOG.append(f"[signal] handler FINISH – done sleeping  (name={instance.name})")


# ── Q2 ────────────────────────────────────────────────────────────────────
Q2_LOG = []
CALLER_THREAD_ID = None


@receiver(post_save, sender=Order)
def thread_check_handler(sender, instance, created, **kwargs):
    if not created or not instance.name.startswith("q2_"):
        return
    handler_tid = threading.current_thread().ident
    same = (handler_tid == CALLER_THREAD_ID)
    Q2_LOG.append(
        f"[signal] handler thread id : {handler_tid}\n"
        f"[caller] caller  thread id : {CALLER_THREAD_ID}\n"
        f"  → same thread? {same}"
    )


# ── Q3 ────────────────────────────────────────────────────────────────────
Q3_LOG = []


@receiver(post_save, sender=Order)
def transaction_check_handler(sender, instance, created, **kwargs):
    """
    Just records that we ran. The *view* will roll back the outer transaction;
    if we share it, the saved row disappears.
    """
    if not created or not instance.name.startswith("q3_"):
        return
    Q3_LOG.append(
        f"[signal] ran inside post_save for '{instance.name}' "
        f"(pk={instance.pk}) – same transaction as the caller"
    )
