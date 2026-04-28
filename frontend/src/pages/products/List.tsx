import React, { useState, useEffect } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import {
  Filter,
  Grid,
  List,
  SlidersHorizontal,
  ChevronDown,
  ChevronUp,
  X,
  Star,
  ShoppingCart
} from 'lucide-react';
import Skeleton from 'react-loading-skeleton';

import { productsApi, ProductSearchParams } from '@/api/products';
import { Product, Category, Brand } from '@/types';
import { formatPrice } from '@/utils/format';

const ProductListPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [showFilters, setShowFilters] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState<number | null>(
    searchParams.get('category_id') ? parseInt(searchParams.get('category_id')!) : null
  );
  const [selectedBrand, setSelectedBrand] = useState<number | null>(
    searchParams.get('brand_id') ? parseInt(searchParams.get('brand_id')!) : null
  );
  const [priceRange, setPriceRange] = useState<{ min?: number; max?: number }>({
    min: searchParams.get('min_price') ? parseFloat(searchParams.get('min_price')!) : undefined,
    max: searchParams.get('max_price') ? parseFloat(searchParams.get('max_price')!) : undefined
  });
  const [sortBy, setSortBy] = useState<string>(
    searchParams.get('sort_by') || 'created_at'
  );
  const [sortOrder, setSortOrder] = useState<string>(
    searchParams.get('sort_order') || 'desc'
  );
  const [page, setPage] = useState(1);
  const [pageSize] = useState(20);
  
  const searchKeyword = searchParams.get('keyword') || '';
  const petType = searchParams.get('pet_type');
  
  const { data: categories, isLoading: categoriesLoading } = useQuery(
    ['categories'],
    () => productsApi.getCategories()
  );
  
  const { data: brands, isLoading: brandsLoading } = useQuery(
    ['brands'],
    () => productsApi.getBrands()
  );
  
  const [params, setParams] = useState<ProductSearchParams>({
    keyword: searchKeyword || undefined,
    category_id: selectedCategory || undefined,
    brand_id: selectedBrand || undefined,
    min_price: priceRange.min,
    max_price: priceRange.max,
    pet_type: petType || undefined,
    sort_by: sortBy,
    sort_order: sortOrder,
    page: page,
    page_size: pageSize
  });
  
  useEffect(() => {
    setParams({
      keyword: searchKeyword || undefined,
      category_id: selectedCategory || undefined,
      brand_id: selectedBrand || undefined,
      min_price: priceRange.min,
      max_price: priceRange.max,
      pet_type: petType || undefined,
      sort_by: sortBy,
      sort_order: sortOrder,
      page: page,
      page_size: pageSize
    });
  }, [searchKeyword, selectedCategory, selectedBrand, priceRange, petType, sortBy, sortOrder, page]);
  
  const { data: productsData, isLoading: productsLoading } = useQuery(
    ['products', params],
    () => productsApi.getProducts(params),
    {
      keepPreviousData: true
    }
  );
  
  const handleApplyFilters = () => {
    const newParams = new URLSearchParams();
    if (searchKeyword) newParams.set('keyword', searchKeyword);
    if (selectedCategory) newParams.set('category_id', selectedCategory.toString());
    if (selectedBrand) newParams.set('brand_id', selectedBrand.toString());
    if (priceRange.min) newParams.set('min_price', priceRange.min.toString());
    if (priceRange.max) newParams.set('max_price', priceRange.max.toString());
    if (petType) newParams.set('pet_type', petType);
    newParams.set('sort_by', sortBy);
    newParams.set('sort_order', sortOrder);
    setSearchParams(newParams);
    setShowFilters(false);
  };
  
  const handleResetFilters = () => {
    setSelectedCategory(null);
    setSelectedBrand(null);
    setPriceRange({});
    setSortBy('created_at');
    setSortOrder('desc');
    setPage(1);
    
    const newParams = new URLSearchParams();
    if (searchKeyword) newParams.set('keyword', searchKeyword);
    setSearchParams(newParams);
  };
  
  const handlePageChange = (newPage: number) => {
    setPage(newPage);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };
  
  const products = productsData?.data || [];
  const total = productsData?.total || 0;
  const totalPages = productsData?.total_pages || 0;
  
  const LoadingSkeleton = () => (
    viewMode === 'grid' ? (
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 md:gap-6">
        {[...Array(12)].map((_, i) => (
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
    ) : (
      <div className="space-y-4">
        {[...Array(8)].map((_, i) => (
          <div key={i} className="card overflow-hidden">
            <div className="flex">
              <Skeleton className="w-48 h-48" />
              <div className="flex-1 p-6 space-y-3">
                <Skeleton className="h-6 w-2/3" />
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-3/4" />
                <div className="flex items-center gap-4">
                  <Skeleton className="h-6 w-24" />
                  <Skeleton className="h-4 w-16" />
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    )
  );
  
  const ProductCard: React.FC<{ product: Product }> = ({ product }) => (
    <Link 
      to={`/products/${product.id}`}
      className="group card card-hover overflow-hidden"
    >
      <div className="relative aspect-square overflow-hidden bg-gray-100">
        <img
          src={product.main_image || 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=宠物产品展示图&image_size=square_hd'}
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
        {product.average_rating && (
          <div className="flex items-center gap-1 mt-2">
            {[...Array(5)].map((_, i) => (
              <Star 
                key={i} 
                className={`w-4 h-4 ${i < Math.floor(product.average_rating) ? 'text-yellow-400 fill-yellow-400' : 'text-gray-300'}`}
              />
            ))}
            <span className="text-xs text-gray-500 ml-1">({product.review_count || 0})</span>
          </div>
        )}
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
        <div className="flex items-center justify-between mt-2 text-xs text-gray-500">
          <span>销量 {product.sales_count || 0}</span>
          <span>库存 {product.stock_quantity || 0}</span>
        </div>
      </div>
    </Link>
  );
  
  const ProductListItem: React.FC<{ product: Product }> = ({ product }) => (
    <Link 
      to={`/products/${product.id}`}
      className="group card card-hover overflow-hidden"
    >
      <div className="flex">
        <div className="relative w-48 h-48 flex-shrink-0 overflow-hidden bg-gray-100">
          <img
            src={product.main_image || 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=宠物产品展示图&image_size=square_hd'}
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
        </div>
        <div className="flex-1 p-6">
          <h3 className="text-lg font-medium text-gray-900 line-clamp-2 group-hover:text-primary-600 transition-colors">
            {product.name}
          </h3>
          {product.short_description && (
            <p className="text-sm text-gray-500 mt-2 line-clamp-2">
              {product.short_description}
            </p>
          )}
          {product.average_rating && (
            <div className="flex items-center gap-1 mt-3">
              {[...Array(5)].map((_, i) => (
                <Star 
                  key={i} 
                  className={`w-4 h-4 ${i < Math.floor(product.average_rating) ? 'text-yellow-400 fill-yellow-400' : 'text-gray-300'}`}
                />
              ))}
              <span className="text-xs text-gray-500 ml-1">{product.average_rating} ({product.review_count || 0} 评价)</span>
            </div>
          )}
          <div className="flex items-center justify-between mt-4">
            <div className="flex items-baseline gap-2">
              <span className="text-2xl font-bold text-red-600">
                {formatPrice(product.sale_price || product.base_price)}
              </span>
              {product.sale_price && (
                <span className="text-sm text-gray-400 line-through">
                  {formatPrice(product.base_price)}
                </span>
              )}
            </div>
            <div className="flex items-center gap-4 text-sm text-gray-500">
              <span>销量 {product.sales_count || 0}</span>
              <span>库存 {product.stock_quantity || 0}</span>
            </div>
          </div>
        </div>
      </div>
    </Link>
  );
  
  return (
    <div className="container-layout py-8">
      {/* Breadcrumb */}
      <nav className="flex items-center gap-2 text-sm text-gray-500 mb-6">
        <Link to="/" className="hover:text-primary-600">首页</Link>
        <span>/</span>
        <span className="text-gray-900">全部商品</span>
        {searchKeyword && (
          <>
            <span>/</span>
            <span className="text-gray-900">搜索: {searchKeyword}</span>
          </>
        )}
      </nav>
      
      <div className="flex flex-col lg:flex-row gap-6">
        {/* Filters Sidebar */}
        <aside className={`${
          showFilters ? 'fixed inset-0 z-50 lg:static lg:z-auto' : 'hidden lg:block'
        }`}>
          {showFilters && (
            <div 
              className="absolute inset-0 bg-black/50 lg:hidden"
              onClick={() => setShowFilters(false)}
            />
          )}
          
          <div className={`relative lg:w-64 ${
            showFilters ? 'absolute right-0 top-0 bottom-0 w-80 bg-white shadow-xl lg:shadow-none' : ''
          }`}>
            <div className="flex items-center justify-between p-4 border-b lg:hidden">
              <h3 className="text-lg font-semibold">筛选</h3>
              <button
                onClick={() => setShowFilters(false)}
                className="p-2 hover:bg-gray-100 rounded-lg"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            
            <div className="p-4 space-y-6 overflow-y-auto max-h-screen lg:max-h-full">
              {/* Categories */}
              <div>
                <h4 className="font-medium text-gray-900 mb-3">商品分类</h4>
                {categoriesLoading ? (
                  <div className="space-y-2">
                    <Skeleton className="h-8 w-full" />
                    <Skeleton className="h-8 w-full" />
                    <Skeleton className="h-8 w-full" />
                  </div>
                ) : (
                  <div className="space-y-2">
                    <button
                      onClick={() => setSelectedCategory(null)}
                      className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors ${
                        selectedCategory === null ? 'bg-primary-50 text-primary-600' : 'hover:bg-gray-50'
                      }`}
                    >
                      全部分类
                    </button>
                    {categories?.map((category: Category) => (
                      <button
                        key={category.id}
                        onClick={() => setSelectedCategory(category.id)}
                        className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors ${
                          selectedCategory === category.id ? 'bg-primary-50 text-primary-600' : 'hover:bg-gray-50'
                        }`}
                      >
                        {category.name}
                      </button>
                    ))}
                  </div>
                )}
              </div>
              
              {/* Brands */}
              <div>
                <h4 className="font-medium text-gray-900 mb-3">品牌</h4>
                {brandsLoading ? (
                  <div className="space-y-2">
                    <Skeleton className="h-8 w-full" />
                    <Skeleton className="h-8 w-full" />
                  </div>
                ) : (
                  <div className="space-y-2">
                    <button
                      onClick={() => setSelectedBrand(null)}
                      className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors ${
                        selectedBrand === null ? 'bg-primary-50 text-primary-600' : 'hover:bg-gray-50'
                      }`}
                    >
                      全部品牌
                    </button>
                    {brands?.slice(0, 10).map((brand: Brand) => (
                      <button
                        key={brand.id}
                        onClick={() => setSelectedBrand(brand.id)}
                        className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors ${
                          selectedBrand === brand.id ? 'bg-primary-50 text-primary-600' : 'hover:bg-gray-50'
                        }`}
                      >
                        {brand.name}
                      </button>
                    ))}
                  </div>
                )}
              </div>
              
              {/* Price Range */}
              <div>
                <h4 className="font-medium text-gray-900 mb-3">价格区间</h4>
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <input
                      type="number"
                      placeholder="最低价"
                      className="input text-sm"
                      value={priceRange.min || ''}
                      onChange={(e) => setPriceRange({ ...priceRange, min: e.target.value ? parseFloat(e.target.value) : undefined })}
                    />
                    <span className="text-gray-400">-</span>
                    <input
                      type="number"
                      placeholder="最高价"
                      className="input text-sm"
                      value={priceRange.max || ''}
                      onChange={(e) => setPriceRange({ ...priceRange, max: e.target.value ? parseFloat(e.target.value) : undefined })}
                    />
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {[
                      { label: '0-50', min: 0, max: 50 },
                      { label: '50-100', min: 50, max: 100 },
                      { label: '100-200', min: 100, max: 200 },
                      { label: '200+', min: 200, max: undefined },
                    ].map((range) => (
                      <button
                        key={range.label}
                        onClick={() => setPriceRange({ min: range.min, max: range.max })}
                        className={`px-3 py-1 text-sm rounded-full border transition-colors ${
                          priceRange.min === range.min && priceRange.max === range.max
                            ? 'border-primary-500 bg-primary-50 text-primary-600'
                            : 'border-gray-200 hover:border-primary-300'
                        }`}
                      >
                        ¥{range.label}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
              
              {/* Action Buttons */}
              <div className="space-y-3 pt-4 border-t">
                <button
                  onClick={handleApplyFilters}
                  className="w-full btn btn-primary"
                >
                  应用筛选
                </button>
                <button
                  onClick={handleResetFilters}
                  className="w-full btn btn-outline"
                >
                  重置筛选
                </button>
              </div>
            </div>
          </div>
        </aside>
        
        {/* Main Content */}
        <main className="flex-1 min-w-0">
          {/* Toolbar */}
          <div className="card p-4 mb-6">
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
              <div className="flex items-center gap-4">
                <button
                  onClick={() => setShowFilters(true)}
                  className="lg:hidden flex items-center gap-2 btn btn-outline"
                >
                  <Filter className="w-4 h-4" />
                  筛选
                </button>
                
                <div className="text-sm text-gray-500">
                  共 <span className="font-medium text-gray-900">{total}</span> 件商品
                </div>
              </div>
              
              <div className="flex items-center gap-4">
                {/* Sort */}
                <div className="flex items-center gap-2">
                  <SlidersHorizontal className="w-4 h-4 text-gray-400" />
                  <select
                    className="input text-sm min-w-0"
                    value={`${sortBy}-${sortOrder}`}
                    onChange={(e) => {
                      const [field, order] = e.target.value.split('-');
                      setSortBy(field);
                      setSortOrder(order);
                    }}
                  >
                    <option value="created_at-desc">最新上架</option>
                    <option value="sales_count-desc">销量最高</option>
                    <option value="view_count-desc">人气最高</option>
                    <option value="base_price-asc">价格从低到高</option>
                    <option value="base_price-desc">价格从高到低</option>
                  </select>
                </div>
                
                {/* View Mode */}
                <div className="hidden sm:flex items-center gap-1 border rounded-lg overflow-hidden">
                  <button
                    onClick={() => setViewMode('grid')}
                    className={`p-2 ${
                      viewMode === 'grid' ? 'bg-primary-50 text-primary-600' : 'text-gray-400 hover:bg-gray-50'
                    }`}
                  >
                    <Grid className="w-5 h-5" />
                  </button>
                  <button
                    onClick={() => setViewMode('list')}
                    className={`p-2 ${
                      viewMode === 'list' ? 'bg-primary-50 text-primary-600' : 'text-gray-400 hover:bg-gray-50'
                    }`}
                  >
                    <List className="w-5 h-5" />
                  </button>
                </div>
              </div>
            </div>
          </div>
          
          {/* Products */}
          {productsLoading ? (
            <LoadingSkeleton />
          ) : products.length === 0 ? (
            <div className="card p-12 text-center">
              <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Grid className="w-8 h-8 text-gray-400" />
              </div>
              <h3 className="text-lg font-medium text-gray-900 mb-2">暂无商品</h3>
              <p className="text-gray-500 mb-6">没有找到符合条件的商品，请尝试其他筛选条件</p>
              <button
                onClick={handleResetFilters}
                className="btn btn-primary"
              >
                清除筛选条件
              </button>
            </div>
          ) : (
            <>
              {viewMode === 'grid' ? (
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 md:gap-6">
                  {products.map((product: Product) => (
                    <ProductCard key={product.id} product={product} />
                  ))}
                </div>
              ) : (
                <div className="space-y-4">
                  {products.map((product: Product) => (
                    <ProductListItem key={product.id} product={product} />
                  ))}
                </div>
              )}
              
              {/* Pagination */}
              {totalPages > 1 && (
                <div className="flex items-center justify-center gap-2 mt-8">
                  <button
                    onClick={() => handlePageChange(page - 1)}
                    disabled={page === 1}
                    className="btn btn-outline btn-sm disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    上一页
                  </button>
                  
                  {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                    let pageNum;
                    if (totalPages <= 5) {
                      pageNum = i + 1;
                    } else if (page <= 3) {
                      pageNum = i + 1;
                    } else if (page >= totalPages - 2) {
                      pageNum = totalPages - 4 + i;
                    } else {
                      pageNum = page - 2 + i;
                    }
                    
                    return (
                      <button
                        key={pageNum}
                        onClick={() => handlePageChange(pageNum)}
                        className={`w-10 h-10 rounded-lg text-sm font-medium transition-colors ${
                          page === pageNum
                            ? 'bg-primary-600 text-white'
                            : 'bg-white border border-gray-200 hover:bg-gray-50'
                        }`}
                      >
                        {pageNum}
                      </button>
                    );
                  })}
                  
                  <button
                    onClick={() => handlePageChange(page + 1)}
                    disabled={page === totalPages}
                    className="btn btn-outline btn-sm disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    下一页
                  </button>
                </div>
              )}
            </>
          )}
        </main>
      </div>
    </div>
  );
};

export default ProductListPage;
