from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pymysql
import json
import os

app = Flask(__name__)
CORS(app)  # 启用CORS支持

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '123456',
    'database': 'db4',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# 预定义的标签列表
PREDEFINED_TAGS = [
    'Java', 'Python', 'JavaScript', 'C++', 'C#', 'Go', 'Rust', 'PHP', 'Ruby', 'Swift',
    'React', 'Vue', 'Angular', 'Node.js', 'Spring Boot', 'Django', 'Flask', 'Express',
    'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Oracle', 'SQL Server',
    '大数据', 'Hadoop', 'Spark', 'Flink', 'Kafka', 'Elasticsearch',
    '人工智能', '机器学习', '深度学习', 'TensorFlow', 'PyTorch', 'NLP', '计算机视觉',
    '云计算', 'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'DevOps',
    '前端开发', '后端开发', '全栈开发', '移动开发', 'iOS', 'Android',
    '测试', '自动化测试', '性能测试', '安全测试',
    '产品经理', '项目管理', '敏捷开发', 'Scrum',
    '数据分析', '数据挖掘', '商业智能', '数据可视化',
    '网络安全', '信息安全', '渗透测试', '密码学',
    '微服务', '分布式系统', '系统架构', '高并发',
    '算法', '数据结构', 'LeetCode', 'ACM'
]

# 获取数据库连接
def get_db_connection():
    connection = pymysql.connect(**DB_CONFIG)
    return connection

# 提供静态文件服务
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    if os.path.exists(os.path.join('.', path)):
        return send_from_directory('.', path)
    else:
        return send_from_directory('.', 'index.html')

# 初始化数据库表
def init_database():
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            # 创建岗位表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    company_name VARCHAR(255) NOT NULL,
                    position_name VARCHAR(255) NOT NULL,
                    salary VARCHAR(100),
                    requirements TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            """)
            
            # 创建标签表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tags (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(50) NOT NULL UNIQUE
                )
            """)
            
            # 创建岗位标签关联表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS job_tags (
                    job_id INT NOT NULL,
                    tag_id INT NOT NULL,
                    PRIMARY KEY (job_id, tag_id),
                    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
                    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
                )
            """)
            
            # 插入预定义标签
            for tag_name in PREDEFINED_TAGS:
                cursor.execute("INSERT IGNORE INTO tags (name) VALUES (%s)", (tag_name,))
            
        connection.commit()
    finally:
        connection.close()

# API路由

# 获取所有预定义标签
@app.route('/api/tags', methods=['GET'])
def get_tags():
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM tags ORDER BY name")
            tags = cursor.fetchall()
        return jsonify(tags)
    finally:
        connection.close()

# 添加岗位
@app.route('/api/jobs', methods=['POST'])
def add_job():
    data = request.json
    company_name = data.get('company_name')
    position_name = data.get('position_name')
    salary = data.get('salary')
    requirements = data.get('requirements')
    tag_ids = data.get('tag_ids', [])
    
    if not company_name or not position_name:
        return jsonify({'error': '公司名称和岗位名称不能为空'}), 400
    
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            # 插入岗位信息
            cursor.execute("""
                INSERT INTO jobs (company_name, position_name, salary, requirements)
                VALUES (%s, %s, %s, %s)
            """, (company_name, position_name, salary, requirements))
            
            job_id = cursor.lastrowid
            
            # 关联标签
            for tag_id in tag_ids:
                cursor.execute("""
                    INSERT INTO job_tags (job_id, tag_id) VALUES (%s, %s)
                """, (job_id, tag_id))
        
        connection.commit()
        return jsonify({'success': True, 'job_id': job_id})
    except Exception as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()

# 获取岗位列表（支持多条件查询）
@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    company_name = request.args.get('company_name', '')
    position_name = request.args.get('position_name', '')
    salary_min = request.args.get('salary_min', '')
    salary_max = request.args.get('salary_max', '')
    tags = request.args.getlist('tags')
    
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            # 构建查询条件
            conditions = []
            params = []
            
            if company_name:
                conditions.append("j.company_name LIKE %s")
                params.append(f"%{company_name}%")
            
            if position_name:
                conditions.append("j.position_name LIKE %s")
                params.append(f"%{position_name}%")
            
            if salary_min:
                conditions.append("j.salary >= %s")
                params.append(salary_min)
            
            if salary_max:
                conditions.append("j.salary <= %s")
                params.append(salary_max)
            
            # 构建SQL查询
            query = """
                SELECT j.*, GROUP_CONCAT(t.name) as tags
                FROM jobs j
                LEFT JOIN job_tags jt ON j.id = jt.job_id
                LEFT JOIN tags t ON jt.tag_id = t.id
            """
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            
            if tags:
                if conditions:
                    query += " AND "
                else:
                    query += " WHERE "
                
                tag_conditions = []
                for tag in tags:
                    tag_conditions.append("t.name = %s")
                    params.append(tag)
                
                query += "(" + " OR ".join(tag_conditions) + ")"
            
            query += " GROUP BY j.id ORDER BY j.updated_at DESC"
            
            cursor.execute(query, params)
            jobs = cursor.fetchall()
            
            # 处理标签字符串为数组
            for job in jobs:
                if job['tags']:
                    job['tags'] = job['tags'].split(',')
                else:
                    job['tags'] = []
        
        return jsonify(jobs)
    finally:
        connection.close()

# 获取单个岗位详情
@app.route('/api/jobs/<int:job_id>', methods=['GET'])
def get_job(job_id):
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            # 获取岗位信息
            cursor.execute("SELECT * FROM jobs WHERE id = %s", (job_id,))
            job = cursor.fetchone()
            
            if not job:
                return jsonify({'error': '岗位不存在'}), 404
            
            # 获取岗位标签
            cursor.execute("""
                SELECT t.* FROM tags t
                JOIN job_tags jt ON t.id = jt.tag_id
                WHERE jt.job_id = %s
            """, (job_id,))
            tags = cursor.fetchall()
            
            job['tags'] = tags
        
        return jsonify(job)
    finally:
        connection.close()

# 更新岗位信息
@app.route('/api/jobs/<int:job_id>', methods=['PUT'])
def update_job(job_id):
    data = request.json
    company_name = data.get('company_name')
    position_name = data.get('position_name')
    salary = data.get('salary')
    requirements = data.get('requirements')
    tag_ids = data.get('tag_ids', [])
    
    if not company_name or not position_name:
        return jsonify({'error': '公司名称和岗位名称不能为空'}), 400
    
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            # 更新岗位信息
            cursor.execute("""
                UPDATE jobs 
                SET company_name = %s, position_name = %s, salary = %s, requirements = %s
                WHERE id = %s
            """, (company_name, position_name, salary, requirements, job_id))
            
            # 删除原有标签关联
            cursor.execute("DELETE FROM job_tags WHERE job_id = %s", (job_id,))
            
            # 添加新的标签关联
            for tag_id in tag_ids:
                cursor.execute("""
                    INSERT INTO job_tags (job_id, tag_id) VALUES (%s, %s)
                """, (job_id, tag_id))
        
        connection.commit()
        return jsonify({'success': True})
    except Exception as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()

# 删除岗位
@app.route('/api/jobs/<int:job_id>', methods=['DELETE'])
def delete_job(job_id):
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM jobs WHERE id = %s", (job_id,))
        
        connection.commit()
        return jsonify({'success': True})
    finally:
        connection.close()

# 获取标签统计数据（用于ECharts图表）
@app.route('/api/tags/stats', methods=['GET'])
def get_tag_stats():
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT t.name, COUNT(jt.job_id) as count
                FROM tags t
                LEFT JOIN job_tags jt ON t.id = jt.tag_id
                GROUP BY t.id, t.name
                ORDER BY count DESC
            """)
            stats = cursor.fetchall()
        
        return jsonify(stats)
    finally:
        connection.close()

# 获取推荐课程（对所有标签都可以推荐课程）
@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    # 预定义的推荐课程链接
    COURSE_RECOMMENDATIONS = {
        'Java': [
            {'title': 'Java基础入门', 'url': 'https://www.bilibili.com/video/BV1TJxCzSEEZ/?spm_id_from=333.337.search-card.all.click'},
            {'title': 'Spring Boot实战', 'url': 'https://www.bilibili.com/video/BV16Wy1BzECp/?spm_id_from=333.337.search-card.all.click'},
            {'title': 'Java高级编程', 'url': 'https://www.bilibili.com/video/BV1TJxCzSEEZ/?spm_id_from=333.337.search-card.all.click'}
        ],
        'Python': [
            {'title': 'Python基础教程', 'url': '#'},
            {'title': 'Django Web开发', 'url': '#'},
            {'title': 'Python数据分析', 'url': '#'}
        ],
        'JavaScript': [
            {'title': 'JavaScript高级程序设计', 'url': '#'},
            {'title': 'Vue.js实战开发', 'url': '#'},
            {'title': 'React全栈开发', 'url': '#'}
        ],
        '大数据': [
            {'title': 'Hadoop大数据技术', 'url': '#'},
            {'title': 'Spark数据处理', 'url': '#'},
            {'title': 'Flink实时计算', 'url': '#'}
        ],
        '人工智能': [
            {'title': '机器学习基础', 'url': '#'},
            {'title': '深度学习入门', 'url': '#'},
            {'title': 'TensorFlow实践', 'url': '#'}
        ],
        'AWS': [
            {'title': 'AWS云服务基础', 'url': '#'},
            {'title': 'AWS解决方案架构', 'url': '#'},
            {'title': 'AWS云计算实战', 'url': '#'}
        ],
        'Android': [
            {'title': 'Android应用开发基础', 'url': '#'},
            {'title': 'Kotlin开发Android应用', 'url': '#'},
            {'title': 'Android高级开发技术', 'url': '#'}
        ],
        'iOS': [
            {'title': 'Swift编程语言', 'url': '#'},
            {'title': 'iOS应用开发实战', 'url': '#'},
            {'title': 'iOS高级开发技巧', 'url': '#'}
        ],
        'React': [
            {'title': 'React基础入门', 'url': '#'},
            {'title': 'React Hooks详解', 'url': '#'},
            {'title': 'React项目实战', 'url': '#'}
        ],
        'Vue': [
            {'title': 'Vue.js基础教程', 'url': '#'},
            {'title': 'Vue组件化开发', 'url': '#'},
            {'title': 'Vue企业级项目实战', 'url': '#'}
        ],
        'Node.js': [
            {'title': 'Node.js后端开发', 'url': '#'},
            {'title': 'Express框架实战', 'url': '#'},
            {'title': 'Node.js微服务架构', 'url': '#'}
        ],
        'Docker': [
            {'title': 'Docker容器技术', 'url': '#'},
            {'title': 'Docker Compose实战', 'url': '#'},
            {'title': '容器化部署实践', 'url': '#'}
        ],
        'Kubernetes': [
            {'title': 'Kubernetes基础入门', 'url': '#'},
            {'title': 'K8s集群管理', 'url': '#'},
            {'title': '容器编排实战', 'url': '#'}
        ]
    }
    
    # 获取查询参数
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 6))
    search = request.args.get('search', '').lower()
    
    # 如果有搜索关键词，则过滤课程
    if search:
        filtered_recommendations = {}
        for tag, courses in COURSE_RECOMMENDATIONS.items():
            # 检查标签名是否匹配搜索关键词
            if search in tag.lower():
                filtered_recommendations[tag] = courses
            else:
                # 检查课程名是否匹配搜索关键词
                filtered_courses = [course for course in courses if search in course['title'].lower()]
                if filtered_courses:
                    filtered_recommendations[tag] = filtered_courses
        COURSE_RECOMMENDATIONS = filtered_recommendations
    
    # 计算分页信息
    total_items = sum(len(courses) for courses in COURSE_RECOMMENDATIONS.values())
    total_pages = (total_items + per_page - 1) // per_page
    
    # 分页处理
    start_index = (page - 1) * per_page
    end_index = start_index + per_page
    
    # 创建分页后的课程推荐数据
    paginated_recommendations = {}
    current_index = 0
    
    for tag, courses in COURSE_RECOMMENDATIONS.items():
        for course in courses:
            if current_index >= start_index and current_index < end_index:
                if tag not in paginated_recommendations:
                    paginated_recommendations[tag] = []
                paginated_recommendations[tag].append(course)
            current_index += 1
            if current_index >= end_index:
                break
        if current_index >= end_index:
            break
    
    # 返回分页结果
    return jsonify({
        'recommendations': paginated_recommendations,
        'pagination': {
            'current_page': page,
            'per_page': per_page,
            'total_items': total_items,
            'total_pages': total_pages
        }
    })

if __name__ == '__main__':
    # 初始化数据库
    init_database()
    # 启动应用
    app.run(debug=True, port=5000)