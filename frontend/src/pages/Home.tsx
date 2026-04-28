import React from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import {
  PawPrint,
  ShoppingCart,
  TrendingUp,
  Star,
  ChevronRight,
  Dog,
  Cat,
  Bird,
  Fish,
  Heart
} from 'lucide-react';
import Skeleton from 'react-loading-skeleton';

import { productsApi } from '@/api/products';
import { Product } from '@/types';
import { formatPrice } from '@/utils/format';

const HomePage: React.FC = () => {
  const { data: products, isLoading: productsLoading } = useQuery(
    ['products'],
    () => productsApi.getProducts({ page: 1, page_size: 12 })
  );
  
  const { data: bestsellers, isLoading: bestsellersLoading } = useQuery(
    ['bestsellers'],
    () => productsApi.getBestsellers(8)
  );
  
  const { data: newArrivals, isLoading: newArrivalsLoading } = useQuery(
    ['newArrivals'],
    () => productsApi.getNewArrivals(8)
  );
  
  const { data: recommendations, isLoading: recommendationsLoading } = useQuery(
    ['personalizedRecommendations'],
    () => productsApi.getPersonalizedRecommendations(12),
    {
      retry: false
    }
  );
  
  const petCategories = [
    { icon: <Dog className="w-8 h-8" />, name: '狗狗用品', slug: 'dog', color: 'bg-blue-100 text-blue-600' },
    { icon: <Cat className="w-8 h-8" />, name: '猫咪用品', slug: 'cat', color: 'bg-purple-100 text-purple-600' },
    { icon: <Bird className="w-8 h-8" />, name: '鸟类用品', slug: 'bird', color: 'bg-green-100 text-green-600' },
    { icon: <Fish className="w-8 h-8" />, name: '水族用品', slug: 'fish', color: 'bg-cyan-100 text-cyan-600' },
  ];
  
  const banners = [
    {
      image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=宠物用品促销横幅，狗狗和猫咪在玩玩具，温暖的背景，促销文字%3A新客专享首单立减30元&image_size=landscape_16_9',
      title: '新客专享',
      subtitle: '首单立减30元',
      buttonText: '立即抢购'
    }
  ];
  
  const ProductCard: React.FC<{ product: Product }> = ({ product }) => (
    <Link 
      to={`/products/${product.id}`}
      className="group card card-hover overflow-hidden"
    >
      <div className="relative aspect-square overflow-hidden bg-gray-100">
        <img
          src={product.main_image || 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=宠物狗粮产品图，专业电商摄影，白色背景&image_size=square_hd'}
          alt={product.name}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
        />
        <div className="absolute top-3 left-3 flex gap-2">
          {product.is_new && (
            <span className="badge badge-danger text-xs">新品</span>
          )}
          {product.is_bestseller && (
            <span className="badge badge-primary text-xs">热卖</span>
          )}
        </div>
        <div className="absolute bottom-0 left-0 right-0 p-3 bg-gradient-to-t from-black/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity">
          <button className="w-full btn btn-primary text-sm">
            <ShoppingCart className="w-4 h-4 mr-2" />
            加入购物车
          </button>
        </div>
      </div>
      <div className="p-4">
        <h3 className="text-sm font-medium text-gray-900 line-clamp-2 group-hover:text-primary-600 transition-colors">
          {product.name}
        </h3>
        <div className="flex items-center gap-1 mt-2">
          {[...Array(5)].map((_, i) => (
            <Star 
              key={i} 
              className={`w-4 h-4 ${i < Math.floor(product.average_rating || 4) ? 'text-yellow-400 fill-yellow-400' : 'text-gray-300'}`}
            />
          ))}
          <span className="text-xs text-gray-500 ml-1">({product.sales_count || 0})</span>
        </div>
        <div className="flex items-baseline gap-2 mt-3">
          <span className="text-lg font-bold text-red-600">
            {formatPrice(product.sale_price || product.base_price)}
          </span>
          {product.sale_price && (
            <span className="text-sm text-gray-400 line-through">
              {formatPrice(product.base_price)}
            </span>
          )}
        </div>
      </div>
    </Link>
  );
  
  const LoadingSkeleton = () => (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 md:gap-6">
      {[...Array(8)].map((_, i) => (
        <div key={i} className="card overflow-hidden">
          <Skeleton className="aspect-square" />
          <div className="p-4 space-y-3">
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-2/3" />
            <div className="flex items-center gap-2">
              <Skeleton className="h-5 w-20" />
              <Skeleton className="h-4 w-16" />
            </div>
          </div>
        </div>
      ))}
    </div>
  );
  
  return (
    <div className="space-y-8 md:space-y-12">
      {/* Hero Banner */}
      <section className="relative bg-gradient-to-r from-primary-600 to-secondary-500 rounded-2xl overflow-hidden">
        <div className="container-layout py-12 md:py-20">
          <div className="max-w-2xl">
            <span className="inline-flex items-center gap-2 bg-white/20 text-white px-4 py-2 rounded-full text-sm font-medium mb-4">
              <PawPrint className="w-4 h-4" />
              宠物用品一站式购物平台
            </span>
            <h1 className="text-3xl md:text-5xl font-bold text-white mb-4">
              为您的爱宠
              <br />
              甄选优质好物
            </h1>
            <p className="text-white/90 text-lg mb-8">
              精选全球宠物用品，从主粮到零食，从玩具到用品，
              让每一只毛孩子都能享受高品质生活。
            </p>
            <div className="flex flex-wrap gap-4">
              <Link to="/products" className="btn btn-lg bg-white text-primary-600 hover:bg-gray-100">
                立即选购
              </Link>
              <Link to="/products?is_new=true" className="btn btn-lg border-2 border-white text-white hover:bg-white/10">
                新品上市
              </Link>
            </div>
          </div>
        </div>
      </section>
      
      {/* Pet Categories */}
      <section className="container-layout">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900">按宠物选购</h2>
          <Link to="/products" className="flex items-center gap-1 text-primary-600 hover:text-primary-700">
            查看全部 <ChevronRight className="w-4 h-4" />
          </Link>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {petCategories.map((category) => (
            <Link
              key={category.slug}
              to={`/products?pet_type=${category.slug}`}
              className="card card-hover p-6 text-center group"
            >
              <div className={`inline-flex items-center justify-center w-16 h-16 rounded-2xl ${category.color} mb-4 group-hover:scale-110 transition-transform`}>
                {category.icon}
              </div>
              <h3 className="font-semibold text-gray-900">{category.name}</h3>
            </Link>
          ))}
        </div>
      </section>
      
      {/* Bestsellers */}
      <section className="container-layout">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-red-100 rounded-xl flex items-center justify-center">
              <TrendingUp className="w-5 h-5 text-red-600" />
            </div>
            <div>
              <h2 className="text-2xl font-bold text-gray-900">热销爆款</h2>
              <p className="text-sm text-gray-500">万千宠主的选择</p>
            </div>
          </div>
          <Link to="/products?is_bestseller=true" className="flex items-center gap-1 text-primary-600 hover:text-primary-700">
            查看更多 <ChevronRight className="w-4 h-4" />
          </Link>
        </div>
        
        {bestsellersLoading ? (
          <LoadingSkeleton />
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 md:gap-6">
            {bestsellers?.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        )}
      </section>
      
      {/* New Arrivals */}
      <section className="container-layout">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-green-100 rounded-xl flex items-center justify-center">
              <Star className="w-5 h-5 text-green-600" />
            </div>
            <div>
              <h2 className="text-2xl font-bold text-gray-900">新品上市</h2>
              <p className="text-sm text-gray-500">最新上架商品</p>
            </div>
          </div>
          <Link to="/products?is_new=true" className="flex items-center gap-1 text-primary-600 hover:text-primary-700">
            查看更多 <ChevronRight className="w-4 h-4" />
          </Link>
        </div>
        
        {newArrivalsLoading ? (
          <LoadingSkeleton />
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 md:gap-6">
            {newArrivals?.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        )}
      </section>
      
      {/* Personalized Recommendations */}
      {recommendations && recommendations.length > 0 && (
        <section className="container-layout">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-primary-100 rounded-xl flex items-center justify-center">
                <Heart className="w-5 h-5 text-primary-600" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-900">为你推荐</h2>
                <p className="text-sm text-gray-500">根据你的浏览记录</p>
              </div>
            </div>
          </div>
          
          {recommendationsLoading ? (
            <LoadingSkeleton />
          ) : (
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 md:gap-6">
              {recommendations?.map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
            </div>
          )}
        </section>
      )}
      
      {/* Features */}
      <section className="container-layout py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          {[
            { icon: '🚚', title: '免费配送', desc: '满99元免运费' },
            { icon: '🎁', title: '正品保障', desc: '100%正品保证' },
            { icon: '💎', title: '会员专享', desc: '积分兑换好礼' },
            { icon: '💬', title: '专业客服', desc: '7x24小时服务' },
          ].map((feature, index) => (
            <div key={index} className="flex items-center gap-4 p-4">
              <span className="text-4xl">{feature.icon}</span>
              <div>
                <h3 className="font-semibold text-gray-900">{feature.title}</h3>
                <p className="text-sm text-gray-500">{feature.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};

export default HomePage;
