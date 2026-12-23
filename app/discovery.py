from collections import Counter, defaultdict, deque
from datetime import datetime, timezone
from .classify import norm

def timestamp(job):
    for value in (job.published_at,job.updated_at):
        if value:
            try:
                d=datetime.fromisoformat(value.replace('Z','+00:00'))
                return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()
            except (ValueError,TypeError,OverflowError): pass
    return 0

def diverse(jobs):
    groups=defaultdict(deque)
    for job in sorted(jobs,key=lambda j:(-timestamp(j),j.id)):
        company=norm(job.company).strip() or job.source_key
        groups[company].append(job)
    active=deque(groups.values()); result=[]
    while active:
        group=active.popleft(); result.append(group.popleft())
        if group: active.append(group)
    return result

def statistics(jobs):
    companies=Counter(j.company for j in jobs)
    return {'total':len(jobs),'companies':len(companies),
        'by_company':dict(companies.most_common()),
        'by_source':dict(Counter(j.source for j in jobs).most_common()),
        'by_area':dict(Counter(a for j in jobs for a in j.areas).most_common()),
        'by_region':dict(Counter(r for j in jobs for r in j.regions).most_common()),
        'by_modality':dict(Counter(j.modality for j in jobs).most_common()),
        'largest_company_share':round(max(companies.values(),default=0)/len(jobs)*100,2) if jobs else 0}
