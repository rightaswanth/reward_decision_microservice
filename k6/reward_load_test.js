import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate } from 'k6/metrics';

const errorRate = new Rate('errors');

export const options = {
  stages: [
    { duration: '10s', target: 50 },   
    { duration: '30s', target: 100 },  
    { duration: '1m', target: 100 },   
    { duration: '10s', target: 0 },    
  ],
  thresholds: {
    http_req_duration: ['p(95)<500', 'p(99)<1000'],  
    http_req_failed: ['rate<0.01'],  
  },
};

const BASE_URL = 'http://localhost:8000/api/v1';

const userIds = Array.from({ length: 1000 }, (_, i) => `user_${i}`);
const merchantIds = ['merchant_1', 'merchant_2', 'merchant_3', 'merchant_4', 'merchant_5'];
const txnTypes = ['UPI', 'CARD', 'WALLET'];

function generatePayload() {
  const userId = userIds[Math.floor(Math.random() * userIds.length)];
  const merchantId = merchantIds[Math.floor(Math.random() * merchantIds.length)];
  const txnType = txnTypes[Math.floor(Math.random() * txnTypes.length)];
  const amount = Math.floor(Math.random() * 900) + 100; // 100-1000
  const txnId = `txn_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;

  return {
    txn_id: txnId,
    user_id: userId,
    merchant_id: merchantId,
    amount: amount,
    txn_type: txnType,
    ts: new Date().toISOString(),
  };
}

export default function () {
  const payload = JSON.stringify(generatePayload());
  
  const params = {
    headers: {
      'Content-Type': 'application/json',
    },
  };

  const res = http.post(`${BASE_URL}/reward/decide`, payload, params);

  const success = check(res, {
    'status is 200': (r) => r.status === 200,
    'has decision_id': (r) => JSON.parse(r.body).decision_id !== undefined,
    'has reward_type': (r) => JSON.parse(r.body).reward_type !== undefined,
  });

  errorRate.add(!success);

  sleep(Math.random() * 0.05);
}
