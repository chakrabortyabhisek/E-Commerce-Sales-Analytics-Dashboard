from flask import Flask, jsonify, render_template
import random
from datetime import datetime, timedelta

app = Flask(__name__)

random.seed(42)

# ─── Data Generation ──────────────────────────────────────────────────────────
CATEGORIES = {
    'Technology':     ['Phones', 'Accessories', 'Machines', 'Copiers'],
    'Furniture':      ['Bookcases', 'Chairs', 'Tables', 'Storage'],
    'Office Supplies':['Paper', 'Binders', 'Pens', 'Labels'],
}
REGIONS  = ['West', 'East', 'Central', 'South']
STATES   = {
    'West':    ['California', 'Washington', 'Oregon', 'Nevada', 'Arizona'],
    'East':    ['New York', 'Pennsylvania', 'New Jersey', 'Massachusetts', 'Virginia'],
    'Central': ['Texas', 'Illinois', 'Ohio', 'Michigan', 'Wisconsin'],
    'South':   ['Florida', 'Georgia', 'North Carolina', 'Tennessee', 'Louisiana'],
}
SHIPS    = ['Same Day', 'First Class', 'Second Class', 'Standard Class']
NAMES    = ['Alice Johnson','Bob Smith','Carol Lee','David Kim','Eva Brown',
            'Frank Davis','Grace Wilson','Henry Moore','Iris Taylor','Jack White',
            'Karen Harris','Leo Martin','Mia Thompson','Noah Garcia','Olivia Martinez',
            'Paul Robinson','Quinn Clark','Rachel Lewis','Sam Walker','Tina Hall']

def _gen_orders(n=5000):
    orders = []
    base = datetime(2022, 1, 1)
    for i in range(n):
        cat  = random.choice(list(CATEGORIES.keys()))
        sub  = random.choice(CATEGORIES[cat])
        qty  = random.randint(1, 10)
        price= round(random.uniform(10, 1500), 2)
        disc = random.choice([0, 0, 0, 0.05, 0.10, 0.15, 0.20])
        sales= round(price * qty * (1 - disc), 2)
        cost = round(price * qty * random.uniform(0.45, 0.80), 2)
        profit = round(sales - cost, 2)
        region = random.choice(REGIONS)
        date = base + timedelta(days=random.randint(0, 900))
        orders.append({
            'order_id':   f'ORD{i+1:06d}',
            'date':       date,
            'customer':   random.choice(NAMES),
            'category':   cat,
            'sub_category': sub,
            'quantity':   qty,
            'unit_price': price,
            'discount':   disc,
            'sales':      sales,
            'cost':       cost,
            'profit':     profit,
            'region':     region,
            'state':      random.choice(STATES[region]),
            'ship_mode':  random.choice(SHIPS),
        })
    return orders

ORDERS = _gen_orders(5000)

# ─── API Endpoints ─────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/executive')
def executive():
    total_rev    = round(sum(o['sales']  for o in ORDERS), 2)
    total_profit = round(sum(o['profit'] for o in ORDERS), 2)
    total_orders = len(set(o['order_id'] for o in ORDERS))
    customers    = len(set(o['customer'] for o in ORDERS))
    margin       = round(total_profit / total_rev * 100, 2) if total_rev else 0
    aov          = round(total_rev / total_orders, 2) if total_orders else 0

    # Monthly trend (last 12 months)
    from collections import defaultdict
    monthly = defaultdict(lambda: {'revenue': 0, 'profit': 0, 'orders': set()})
    for o in ORDERS:
        key = o['date'].strftime('%Y-%m')
        monthly[key]['revenue'] += o['sales']
        monthly[key]['profit']  += o['profit']
        monthly[key]['orders'].add(o['order_id'])
    sorted_months = sorted(monthly.keys())[-12:]
    trend = [{'month': m,
               'revenue': round(monthly[m]['revenue'], 2),
               'profit':  round(monthly[m]['profit'],  2),
               'orders':  len(monthly[m]['orders'])} for m in sorted_months]

    return jsonify({
        'total_revenue': total_rev,
        'total_profit':  total_profit,
        'total_orders':  total_orders,
        'customers':     customers,
        'profit_margin': margin,
        'avg_order_value': aov,
        'monthly_trend': trend,
    })

@app.route('/api/sales')
def sales():
    from collections import defaultdict
    # By category
    cat_data = defaultdict(lambda: {'revenue': 0, 'profit': 0, 'orders': 0})
    sub_data = defaultdict(lambda: {'revenue': 0, 'profit': 0, 'units': 0})
    ship_data= defaultdict(float)
    for o in ORDERS:
        cat_data[o['category']]['revenue'] += o['sales']
        cat_data[o['category']]['profit']  += o['profit']
        cat_data[o['category']]['orders']  += 1
        sub_data[o['sub_category']]['revenue'] += o['sales']
        sub_data[o['sub_category']]['profit']  += o['profit']
        sub_data[o['sub_category']]['units']   += o['quantity']
        ship_data[o['ship_mode']] += 1

    categories = [{'name': k,
                   'revenue': round(v['revenue'], 2),
                   'profit':  round(v['profit'],  2),
                   'orders':  v['orders']} for k, v in sorted(cat_data.items(), key=lambda x:-x[1]['revenue'])]
    sub_categories = [{'name': k,
                       'revenue': round(v['revenue'], 2),
                       'profit':  round(v['profit'],  2),
                       'units':   v['units']} for k, v in sorted(sub_data.items(), key=lambda x:-x[1]['revenue'])[:10]]
    shipping = [{'mode': k, 'count': int(v)} for k, v in sorted(ship_data.items(), key=lambda x:-x[1])]

    # weekly trend
    from collections import defaultdict
    weekly = defaultdict(float)
    for o in ORDERS:
        week = o['date'].strftime('%Y-W%U')
        weekly[week] += o['sales']
    weekly_trend = [{'week': k, 'revenue': round(v, 2)} for k, v in sorted(weekly.items())[-20:]]

    return jsonify({'categories': categories, 'sub_categories': sub_categories,
                    'shipping': shipping, 'weekly_trend': weekly_trend})

@app.route('/api/customers')
def customers():
    from collections import defaultdict
    cust_data = defaultdict(lambda: {'revenue': 0, 'profit': 0, 'orders': set(), 'last_order': None})
    for o in ORDERS:
        c = o['customer']
        cust_data[c]['revenue'] += o['sales']
        cust_data[c]['profit']  += o['profit']
        cust_data[c]['orders'].add(o['order_id'])
        if cust_data[c]['last_order'] is None or o['date'] > cust_data[c]['last_order']:
            cust_data[c]['last_order'] = o['date']

    top_customers = sorted(
        [{'name': k, 'revenue': round(v['revenue'],2), 'profit': round(v['profit'],2),
          'orders': len(v['orders']), 'last_order': v['last_order'].strftime('%Y-%m-%d')} for k, v in cust_data.items()],
        key=lambda x: -x['revenue'])[:10]

    ref_date = datetime(2024, 7, 1)
    rfm = []
    for name, v in cust_data.items():
        recency = (ref_date - v['last_order']).days
        freq    = len(v['orders'])
        monetary= round(v['revenue'], 2)
        if monetary > 15000: seg = 'Champions'
        elif monetary > 8000: seg = 'Loyal'
        elif freq > 5: seg = 'Potential Loyalist'
        elif recency < 90: seg = 'Recent'
        else: seg = 'At Risk'
        rfm.append({'name': name, 'recency': recency, 'frequency': freq, 'monetary': monetary, 'segment': seg})

    from collections import Counter
    seg_counts = Counter(r['segment'] for r in rfm)
    segments = [{'segment': k, 'count': v} for k, v in seg_counts.items()]

    # Discount distribution
    disc_buckets = {'0%': 0, '5%': 0, '10%': 0, '15%': 0, '20%': 0}
    for o in ORDERS:
        key = f"{int(o['discount']*100)}%"
        if key in disc_buckets:
            disc_buckets[key] += 1
    discounts = [{'label': k, 'count': v} for k, v in disc_buckets.items()]

    return jsonify({'top_customers': top_customers, 'segments': segments,
                    'discounts': discounts, 'total_customers': len(cust_data)})

@app.route('/api/regional')
def regional():
    from collections import defaultdict
    reg_data = defaultdict(lambda: {'revenue': 0, 'profit': 0, 'orders': 0})
    state_data = defaultdict(lambda: {'revenue': 0, 'profit': 0, 'orders': 0, 'region': ''})
    for o in ORDERS:
        r = o['region']
        reg_data[r]['revenue'] += o['sales']
        reg_data[r]['profit']  += o['profit']
        reg_data[r]['orders']  += 1
        state_data[o['state']]['revenue'] += o['sales']
        state_data[o['state']]['profit']  += o['profit']
        state_data[o['state']]['orders']  += 1
        state_data[o['state']]['region']   = r

    regions = [{'region': k, 'revenue': round(v['revenue'],2), 'profit': round(v['profit'],2),
                'orders': v['orders'], 'margin': round(v['profit']/v['revenue']*100,1) if v['revenue'] else 0}
               for k, v in sorted(reg_data.items(), key=lambda x:-x[1]['revenue'])]

    states = [{'state': k, 'revenue': round(v['revenue'],2), 'profit': round(v['profit'],2),
               'orders': v['orders'], 'region': v['region']}
              for k, v in sorted(state_data.items(), key=lambda x:-x[1]['revenue'])[:15]]

    return jsonify({'regions': regions, 'states': states})

@app.route('/api/profitability')
def profitability():
    from collections import defaultdict
    cat_profit = defaultdict(lambda: {'revenue': 0, 'profit': 0})
    sub_profit = defaultdict(lambda: {'revenue': 0, 'profit': 0, 'category': ''})
    disc_profit= defaultdict(lambda: {'revenue': 0, 'profit': 0, 'count': 0})
    for o in ORDERS:
        cat_profit[o['category']]['revenue'] += o['sales']
        cat_profit[o['category']]['profit']  += o['profit']
        sub_profit[o['sub_category']]['revenue'] += o['sales']
        sub_profit[o['sub_category']]['profit']  += o['profit']
        sub_profit[o['sub_category']]['category'] = o['category']
        dk = f"{int(o['discount']*100)}%"
        disc_profit[dk]['revenue'] += o['sales']
        disc_profit[dk]['profit']  += o['profit']
        disc_profit[dk]['count']   += 1

    cat_margins = [{'category': k, 'revenue': round(v['revenue'],2), 'profit': round(v['profit'],2),
                    'margin': round(v['profit']/v['revenue']*100,1) if v['revenue'] else 0}
                   for k, v in cat_profit.items()]
    sub_margins = [{'sub_category': k, 'revenue': round(v['revenue'],2), 'profit': round(v['profit'],2),
                    'category': v['category'],
                    'margin': round(v['profit']/v['revenue']*100,1) if v['revenue'] else 0}
                   for k, v in sorted(sub_profit.items(), key=lambda x:-x[1]['profit'])[:12]]
    disc_impact = [{'discount': k, 'revenue': round(v['revenue'],2), 'profit': round(v['profit'],2),
                    'margin': round(v['profit']/v['revenue']*100,1) if v['revenue'] else 0,
                    'count': v['count']}
                   for k, v in sorted(disc_profit.items())]

    return jsonify({'category_margins': cat_margins, 'sub_margins': sub_margins,
                    'discount_impact': disc_impact})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
