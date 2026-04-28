export const formatPrice = (price: number | string | undefined): string => {
  if (price === undefined || price === null) {
    return '¥0.00';
  }
  const numPrice = typeof price === 'string' ? parseFloat(price) : price;
  return `¥${numPrice.toFixed(2)}`;
};

export const formatDate = (dateString: string | Date, format: string = 'YYYY-MM-DD'): string => {
  const date = typeof dateString === 'string' ? new Date(dateString) : dateString;
  
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  const seconds = String(date.getSeconds()).padStart(2, '0');
  
  return format
    .replace('YYYY', String(year))
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hours)
    .replace('mm', minutes)
    .replace('ss', seconds);
};

export const formatDateTime = (dateString: string | Date): string => {
  return formatDate(dateString, 'YYYY-MM-DD HH:mm:ss');
};

export const formatNumber = (num: number | string): string => {
  const numValue = typeof num === 'string' ? parseFloat(num) : num;
  if (isNaN(numValue)) {
    return '0';
  }
  if (numValue >= 10000) {
    return `${(numValue / 10000).toFixed(1)}万`;
  }
  if (numValue >= 1000) {
    return numValue.toLocaleString();
  }
  return numValue.toString();
};

export const truncateText = (text: string, maxLength: number): string => {
  if (text.length <= maxLength) {
    return text;
  }
  return text.slice(0, maxLength) + '...';
};

export const formatOrderStatus = (status: string): { text: string; color: string } => {
  const statusMap: Record<string, { text: string; color: string }> = {
    pending_payment: { text: '待付款', color: 'text-orange-600 bg-orange-50' },
    paid: { text: '已付款', color: 'text-blue-600 bg-blue-50' },
    processing: { text: '处理中', color: 'text-purple-600 bg-purple-50' },
    shipped: { text: '已发货', color: 'text-cyan-600 bg-cyan-50' },
    delivered: { text: '已送达', color: 'text-green-600 bg-green-50' },
    completed: { text: '已完成', color: 'text-green-700 bg-green-100' },
    cancelled: { text: '已取消', color: 'text-gray-600 bg-gray-50' },
    refunded: { text: '已退款', color: 'text-red-600 bg-red-50' },
    after_sales: { text: '售后中', color: 'text-yellow-600 bg-yellow-50' },
  };
  
  return statusMap[status] || { text: status, color: 'text-gray-600 bg-gray-50' };
};

export const formatPaymentStatus = (status: string): { text: string; color: string } => {
  const statusMap: Record<string, { text: string; color: string }> = {
    pending: { text: '待支付', color: 'text-orange-600' },
    processing: { text: '处理中', color: 'text-blue-600' },
    success: { text: '支付成功', color: 'text-green-600' },
    failed: { text: '支付失败', color: 'text-red-600' },
    cancelled: { text: '已取消', color: 'text-gray-600' },
    refunded: { text: '已退款', color: 'text-yellow-600' },
  };
  
  return statusMap[status] || { text: status, color: 'text-gray-600' };
};

export const formatPetType = (type: string): string => {
  const typeMap: Record<string, string> = {
    dog: '狗狗',
    cat: '猫咪',
    bird: '鸟类',
    fish: '水族',
    hamster: '仓鼠',
    rabbit: '兔子',
    other: '其他',
  };
  
  return typeMap[type] || type;
};

export const formatSubscriptionStatus = (status: string): { text: string; color: string } => {
  const statusMap: Record<string, { text: string; color: string }> = {
    active: { text: '订阅中', color: 'text-green-600 bg-green-50' },
    paused: { text: '已暂停', color: 'text-yellow-600 bg-yellow-50' },
    cancelled: { text: '已取消', color: 'text-gray-600 bg-gray-50' },
    expired: { text: '已过期', color: 'text-red-600 bg-red-50' },
  };
  
  return statusMap[status] || { text: status, color: 'text-gray-600 bg-gray-50' };
};

export const debounce = <T extends (...args: any[]) => any>(
  func: T,
  wait: number
): ((...args: Parameters<T>) => void) => {
  let timeoutId: NodeJS.Timeout | null = null;
  
  return (...args: Parameters<T>) => {
    if (timeoutId) {
      clearTimeout(timeoutId);
    }
    timeoutId = setTimeout(() => {
      func(...args);
    }, wait);
  };
};

export const throttle = <T extends (...args: any[]) => any>(
  func: T,
  limit: number
): ((...args: Parameters<T>) => void) => {
  let inThrottle = false;
  
  return (...args: Parameters<T>) => {
    if (!inThrottle) {
      func(...args);
      inThrottle = true;
      setTimeout(() => {
        inThrottle = false;
      }, limit);
    }
  };
};
