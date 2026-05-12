from db.database import engine, Base
from db.crud import create_knowledge_base
from db.database import SessionLocal

def init_database():
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    knowledge_items = [
        {
            "title": "退款政策说明",
            "content": "我们提供7天无理由退款服务。如需退款，请在订单完成后7日内联系客服，并提供订单号。退款将在3-5个工作日内原路返回。",
            "category": "退款",
            "tags": "退款,政策,订单"
        },
        {
            "title": "订单查询指南",
            "content": "您可以通过以下方式查询订单状态：1. 登录账号后进入'我的订单'页面；2. 使用订单号在首页搜索框查询；3. 联系客服提供订单号查询。",
            "category": "订单",
            "tags": "订单,查询,状态"
        },
        {
            "title": "产品配置说明",
            "content": "我们的产品支持多种配置选项，包括基础版、专业版和企业版。基础版适合个人用户，专业版适合中小型团队，企业版提供定制化服务。具体配置包括存储空间、用户数量、API调用次数等。",
            "category": "产品",
            "tags": "产品,配置,版本"
        },
        {
            "title": "常见问题解答",
            "content": "Q: 如何修改收货地址？A: 在订单发货前，可以在'我的订单'中修改收货地址。Q: 如何联系客服？A: 可以通过在线聊天、电话或邮件联系我们。Q: 支持哪些支付方式？A: 支持支付宝、微信支付、银行卡等多种支付方式。",
            "category": "faq",
            "tags": "常见问题,FAQ,解答"
        },
        {
            "title": "服务费用说明",
            "content": "我们的服务费用根据使用量计算，基础服务免费，高级功能按使用次数收费。详细价格请参考官网定价页面。企业客户可享受定制化报价和专属优惠。",
            "category": "价格",
            "tags": "费用,价格,收费"
        },
        {
            "title": "物流配送说明",
            "content": "我们与多家物流公司合作，提供标准配送和加急配送服务。标准配送通常需要3-5个工作日，加急配送可在1-2个工作日送达。偏远地区可能需要额外时间。",
            "category": "物流",
            "tags": "物流,配送,快递"
        },
        {
            "title": "售后服务保障",
            "content": "我们提供完善的售后服务保障，包括产品保修、技术支持、在线帮助中心等。产品保修期为一年，保修期内可享受免费维修服务。技术支持团队7x24小时在线。",
            "category": "售后",
            "tags": "售后,服务,保障"
        },
        {
            "title": "账户安全指南",
            "content": "为保障您的账户安全，请定期更换密码，启用双重认证功能，不要向他人泄露账户信息。如发现异常登录，请立即修改密码并联系客服。",
            "category": "安全",
            "tags": "安全,账户,密码"
        }
    ]
    
    for item in knowledge_items:
        create_knowledge_base(db, **item)
    
    db.close()
    print("Database initialized successfully with sample knowledge base.")

if __name__ == "__main__":
    init_database()
