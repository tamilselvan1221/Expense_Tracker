class AnalysisAgent:
    def __init__(self):
        pass

    def analyze(self, transactions):
        """
        Analyze transaction data to provide summaries.
        """
        if not transactions:
            return {
                "total_spending": 0,
                "category_breakdown": {},
                "top_merchants": [],
                "count": 0
            }

        total_spending = sum(t.get('amount', 0) for t in transactions if t.get('type') == 'debit')
        
        category_breakdown = {}
        merchant_spending = {}
        
        for t in transactions:
            cat = t.get('category', 'Others')
            amt = t.get('amount', 0)
            merchant = t.get('merchant', 'Unknown')
            
            # Category breakdown
            category_breakdown[cat] = category_breakdown.get(cat, 0) + amt
            
            # Merchant spending
            merchant_spending[merchant] = merchant_spending.get(merchant, 0) + amt

        # Sort merchants by spending
        top_merchants = sorted(
            [{"name": m, "amount": a} for m, a in merchant_spending.items()],
            key=lambda x: x['amount'],
            reverse=True
        )[:5]

        return {
            "total_spending": round(total_spending, 2),
            "category_breakdown": {k: round(v, 2) for k, v in category_breakdown.items()},
            "top_merchants": top_merchants,
            "count": len(transactions)
        }
