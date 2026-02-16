#Cerebro matematico (taxa de sucesso = aprovações/total de tentativas)

def check_anomaly(logs, threshold=0.9):

    recent_logs = logs[-5:]
    if not recent_logs:
        return False, 0.0

    total = len(recent_logs)

    approved = [t for t in recent_logs if t['status'] == 'approved']
    success_rate = len(approved) / total

    if success_rate < threshold:
        return True, success_rate

    return False, success_rate