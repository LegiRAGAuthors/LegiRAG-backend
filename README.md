

# Rag 应用

本项目旨在结合RAG（Retrieval-Augmented Generation）技术，提升大模型在法律领域的准确性与可靠性。项目采用 ChromaDB 构建向量数据库，提供高效的检索能力，并以智谱 AI 作为基础大模型。通过检索相关法律条款与材料，生成针对性的提示词（prompt），以引导大模型输出更符合法律应用场景的优质结果。



## 目录

- [上手指南](#上手指南)
  - [开发前的配置要求](#开发前的配置要求)
  - [安装步骤](#安装步骤)
- [文件目录说明](#文件目录说明)
- [开发框架](#开发框架)
- [部署](#部署)
- [使用到的框架](#使用到的框架)
- [版本控制](#版本控制)

### 上手指南

请将app/core/rag.py 中的"client"替换为"your_client";将"qdrant_client"替换为"your_qdrant_client"。
具体来说，需要将大模型的client替换为你自己的API key，将向量数据库的连接端口替换为你运行向量数据库的host和port。 


###### 开发前的配置要求
参照requirements.txt

###### **安装步骤**

1. 获得免费的API key： [https://bigmodel.cn/dev/activities/free/glm-4-plus](https://bigmodel.cn/dev/activities/free/glm-4-plus)

2. 下载仓库

```sh
//使用HTTP
git clone http://172.29.4.49/2025seiii-102-IterateX/iterate3_backend_core.git
//使用SSH
git clone ssh://git@172.29.4.49:8888/2025seiii-102-IterateX/iterate3_backend_core.git
```

3. 按照知识数据库的README部署好知识数据库：

```
http://172.29.4.49/2025seiii-102-IterateX/qdrant_demo.git
```

4. 修改`./core/rag.py`，根据你的apikey替换此处的apikey（因为该apiKey可能已被开发者删除），根据你自己的知识数据库的部署方式（直接在本地/使用容器）来选择chroma_clientd的初始化方式

```
client = ZhipuAI(api_key="d5a1b22f8d1846a680c0eaad982904da.pH397fS3z5A1H1gO")
qdrant = QdrantClient(host="10.54.11.157", port=6333)
# qdrant = QdrantClient(host="localhost", port=6333)
```

5. 在数据库中插入问卷的问题：

```sql
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('1', '诈骗罪');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('1', '1', '你属于以下哪一方', '4', '行为人', '行为人家属', '被害人', '被害人家属'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '1', '该案件是否已经到了执行阶段', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '3', '1', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('4', '1', '行为人实施诈骗行为时处于以下哪个年龄段', '4', '不满14周岁', '已满14周岁，未满18周岁', '已满十八周岁，不满75周岁', '75周岁及以上');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '5', '1', '行为人有以下哪种情形', '4', '患有严重疾病，生活不能自理', '是怀孕的妇女', '是正在哺乳自己孩子的妇女', '以上情形都没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '6', '1', '行为人具有以下哪种情形', '2', '实施电信诈骗', '实施一般诈骗'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '7', '1', '行为人是否骗到了财物', '2', '是', '否'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '8', '1', '行为人骗取的财物价值是否能确定', '2', '能确定', '不能确定'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '9', '1', '行为人骗取的财物价值为多少', '4', '三千元以下', '三千元至一万元', '一万元至十万元', '十万元以上'); 
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('2', '交通肇事罪');

INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('1', '2', '你属于以下哪一方', '4', '行为人', '行为人家属', '被害人', '被害人家属'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '2', '该案件是否已经到了执行阶段', '2', '是', '否'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('3', '2', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '4', '2', '行为人实施诈骗行为时处于以下哪个年龄段', '4', '不满14周岁', '已满14周岁，未满18周岁', '已满十八周岁，不满75周岁', '75周岁及以上'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('5', '2', '实施该行为时，行为人的精神状态属于以下哪种情形', '4', '精神状态正常的人', '间歇性精神病人', '尚未完全丧失辨认或控制自己行为能力的精神病人', '完全丧失辨认和控制自己行为能力的精神病人'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '6', '2', '行为人有以下哪些情形', '4', '聋', '哑', '以上情形都没有', '不清楚'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '7', '2', '行为人有以下哪些情形', '4', '患有严重疾病，生活不能自理', '是正在怀孕的妇女', '是正在哺乳自己孩子的妇女', '以上情形都没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '8', '2', '驾驶人在此次事故中负何种责任', '4', '全部责任', '主要责任', '次要责任', '其他'); 
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('3', '危险驾驶罪');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('1', '3', '行为人驾驶的是不是机动车？', '2', '是', '不是'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('2', '3', '行为人从事的是以下哪种业务？', '4', '校车业务', '旅客运输业务', '货物运输业务', '以上都不是'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('3', '3', '实施危险驾驶行为时，行为人驾车行驶的道路是以下哪种？', '4', '高速道路', '城市快速路', '事故易发路段', '其他路段'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('4', '3', '行为人是否有饮酒后驾驶行为？', '2', '是', '否'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('5', '3', '行为人是否有超速驾驶行为？', '2', '是', '否'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('6', '3', '行为人是否有超载驾驶行为？', '2', '是', '否'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('7', '3', '行为人是否有违规运输危险化学品行为？', '2', '是', '否'); 
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('8', '3', '行为人驾驶的车辆属于以下哪一类型？', '4',
'大型载客汽车：指车长大于或等于6米或者乘坐人数大于或等于20人的载客汽车',
'中型载客汽车：指车长小于6米且乘坐人数10到19人的载客汽车',
'小型载客汽车：车长小于6米且乘坐人数小于或等于9人的载客汽车，但不包括微型载客汽车',
'微型载客汽车：车长小于或等于3.5米，且内燃机气缸总排量小于或等于1000ml（纯电动为驱动电机总峰值功率≤15kW），乘坐人数≤9人的载客汽车');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('9', '3', '该案件是否已经到了执行阶段？', '2',  '是', '否'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '10', '3', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '11', '3', '行为人是否聋或哑', '2', '是', '否'); 
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('4', '贪污罪');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('1', '4', '行为人属于以下哪种身份？', '4', '国家机关或国有单位公务人员（如国家机关工作人员、国有企业/事业单位/人民团体从事公务人员）', '公务委派或财产管理人员（如被国有单位委派到非公单位履职、或受托管理国有财产人员）', '村居基层组织人员（如村委会、居委会等组织的工作人员）', '不属于以上身份'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '4', '该案件是否已经到了执行阶段', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '3', '4', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '4', '4', '行为人是否利用职务便利非法占有公共财物？', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '5', '4', '行为人用以下哪种手段非法占有了公共财物？', '4', '侵吞', '窃取','骗取','其他');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '6', '4', '行为人占有公共财物的数额共计多少？', '4', '三万元以下', '三万元至二十万元', '二十万元至一百五十万元', '一百五十万元以上'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '7', '4', '行为人存在以下哪种情形？', '4', '涉及特定款物贪污或将赃款赃物用于非法活动（如贪污救灾、防疫、扶贫等专项资金，或使用赃款赃物从事非法行为）', '有纪律处分或犯罪记录（如因贪污、受贿、挪用等受过党纪/行政处分，或曾因故意犯罪被追究刑责）', '拒不交代或配合追赃，造成严重后果（如隐匿赃款去向、不配合追缴、造成恶劣影响）', '上述情形均无'); 
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) 
VALUES ('5', '行贿罪');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) 
VALUES 
('1', '5', '行为人属于以下哪一主体？（依据所得归属判断）', '2', '个人', '单位');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`) 
VALUES 
('2', '5', '如果行为人是个人是否是国家工作人员', '3', '是', '否', '不是个人');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`) 
VALUES 
('3', '5', '如果行为人有以下哪些行为？', '3', 
'为谋取不正当利益，给予他人财物', 
'在经济往来中违反规定给予他人财物、回扣或手续费等', 
'没有上述行为');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`) 
VALUES 
('4', '5', '行为人行贿的对象属于以下哪一类？', '3', 
'个人', 
'国家机关或国有单位', 
'其他单位');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('5', '5', '如果是个人，行为人向以下哪类人员行贿？', '4', 
'具有公职身份的国家工作人员', 
'间接履职或特殊管理职责人员', 
'与公职人员关系密切的个人', 
'外国、国际组织人员或其他非公职人员');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('6', '5', '行为人向该人员行贿的金额是多少？', '4', 
'三万元以下', 
'五十万元以上不满一百万元', 
'一百万元以上不满五百万元', 
'五百万元以上');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('7', '5', '行为人在行贿时具有以下哪类情形？', '4', 
'行贿对象或金额影响重大', 
'谋取职务或具体利益', 
'影响司法或监管秩序，造成严重后果', 
'无上述情形');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('8', '5', '行为人在行贿时，具有以下哪种特殊情形？', '4', 
'多次行贿或向多人行贿', 
'在国家重点工程或重大项目中行贿', 
'在特定重点领域行贿并实施违法犯罪活动', 
'上述情形都没有');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) 
VALUES 
('9', '5', '该案件是否已经到了执行阶段？', '2', '是', '否');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) 
VALUES 
('10', '5', '行为人有没有被公安机关采取强制措施？', '2', '有', '没有');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) 
VALUES 
('11', '5', '行为人是否聋或哑或盲？', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) 
VALUES ('6', '受贿罪');


INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('1', '6', '行为人属于以下哪种身份？', '4', 
'国家机关/国有单位工作人员（含事业单位、国企、人民团体公务人员）',
'受委派在非国有单位履职人员',
'村委会等基层组织或依法履职的其他人员',
'不属于上述身份');


INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) 
VALUES 
('2', '6', '该案件是否已经到了执行阶段', '2', '是', '否');


INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) 
VALUES 
('3', '6', '行为人有没有被公安机关采取强制措施', '2', '有', '没有');


INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('4', '6', '行为人有以下哪种情形？', '4', 
'患有严重疾病，生活不能自理', 
'正在怀孕的妇女', 
'正在哺乳自己孩子的妇女', 
'以上情形都没有');


INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('5', '6', '行为人具有以下哪种行为？', '4', 
'主动或变相索贿', 
'收受财物为他人谋取利益', 
'收受回扣、手续费等归个人所有', 
'无上述行为');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('6', '6', '行为人受贿的财物数额共计多少？', '4', 
'3万元以下', 
'3万元至20万元', 
'20万元至150万元', 
'150万元以上');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('7', '6', '行为人存在以下哪些情形？', '4',
'多次索贿或谋取职务利益',
'造成严重后果或影响公共利益',
'曾因违纪违法受过处分或追责',
'无上述情形');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) 
VALUES 
('8', '6', '行为人是否是中国共产党党员？', '2', '是', '不是');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('7', '盗窃罪');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('1', '7', '你属于以下哪一方', '4', '行为人', '行为人家属', '被害人', '被害人家属'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '7', '该案件是否已经到了执行阶段', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '3', '7', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`, `optionD`) VALUES ( '4', '7', '行为人盗窃时处于以下哪个年龄段？', '4', '不满14周岁或75周岁及以上', '已满14周岁，不满16周岁', '已满16周岁，不满18周岁', '已满18周岁，不满75周岁'); 
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES ('5', '7', '实施该行为时，行为人的精神状态属于以下哪种？（需司法鉴定资质医院或司法鉴定机构认定，不能主观判断）', 
'4', 
'精神状态正常的人', 
'间歇性精神病人', 
'尚未完全丧失辨认或控制自己行为能力的精神病人',
'完全丧失辨认或控制自己行为能力的精神病人');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '6', '7', '行为人是否患有严重生活疾病，生活不能自理', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('7', '7', '行为人是以下哪种盗窃情形？', 
'4', 
'入户盗窃', 
'携带凶器盗窃', 
'在公共场所或公共交通工具上扒窃', 
'多次盗窃');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '8', '7', '是否取得了财物', '2', '是', '否');  
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '9', '7', '行为人取得的财物价值为多少', '4', '三千元以下', '三千元至一万元', '一万元至十万元', '十万元以上'); 
INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('10', '7', '行为人存在以下哪种情形？', '4',
'曾因盗窃受过刑事或行政处罚、或在突发事件期间盗窃',
'盗窃弱势群体财物（如残疾人、孤寡老人、丧失劳动能力者）或医院病人财物',
'盗窃救灾、优抚、扶贫等专项款物，或组织未成年人盗窃',
'不存在上述情形');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('8', '抢劫罪');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('1', '8', '你属于以下哪一方', '4', '行为人', '行为人家属', '被害人', '被害人家属'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '8', '该案件是否已经到了执行阶段', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '3', '8', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`, `optionD`) VALUES ( '4', '8', '行为人抢劫时处于以下哪个年龄段？', '4', '不满14周岁或75周岁及以上', '已满14周岁，不满16周岁', '已满16周岁，不满18周岁', '已满18周岁，不满75周岁'); 
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES ('5', '8', '实施该行为时，行为人的精神状态属于以下哪种？（需司法鉴定资质医院或司法鉴定机构认定，不能主观判断）', 
'4', 
'精神状态正常的人', 
'间歇性精神病人', 
'尚未完全丧失辨认或控制自己行为能力的精神病人',
'完全丧失辨认或控制自己行为能力的精神病人');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '6', '8', '行为人是否患有严重生活疾病，生活不能自理', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('7', '8', '行为人存在以下哪种抢劫情形？', '4',
'入户、公共交通工具、或金融机构抢劫',
'多次抢劫、抢劫数额巨大、或致人重伤死亡',
'冒充军人或警察抢劫、或持枪抢劫',
'不存在上述情形');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '8', '8', '是否取得了财物', '2', '是', '否');  
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '9', '8', '行为人取得的财物价值为多少', '4', '三千元以下', '三千元至一万元', '一万元至十万元', '十万元以上'); 
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('9', '敲诈勒索罪');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('1', '9', '你属于以下哪一方', '4', '行为人', '行为人家属', '被害人', '被害人家属'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '9', '该案件是否已经到了执行阶段', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '3', '9', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`, `optionD`) VALUES ( '4', '9', '行为人敲诈勒索时处于以下哪个年龄段？', '4', '不满14周岁或75周岁及以上', '已满14周岁，不满16周岁', '已满16周岁，不满18周岁', '已满18周岁，不满75周岁'); 
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES ('5', '9', '实施该行为时，行为人的精神状态属于以下哪种？（需司法鉴定资质医院或司法鉴定机构认定，不能主观判断）', 
'4', 
'精神状态正常的人', 
'间歇性精神病人', 
'尚未完全丧失辨认或控制自己行为能力的精神病人',
'完全丧失辨认或控制自己行为能力的精神病人');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '6', '9', '行为人是否盲或聋或哑', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '7', '9', '行为人有以下哪种情形', '4', '患有严重疾病，生活不能自理', '是怀孕的妇女', '是正在哺乳自己孩子的妇女', '以上情形都没有'); 
INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('8', '9', '行为人存在以下哪种情形？', '4',
'多次进行敲诈勒索（两年内3次及以上）',
'为索取财物，多次在网上以发布、删除等方式处理网络信息威胁、要挟他人',
'存在其他严重情节或后果（如造成心理伤害或经济损失）',
'无以上情形');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '9', '9', '是否取得了财物', '2', '是', '否');  
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '10', '9', '行为人取得的财物价值为多少', '4', '三千元以下', '三千元至一万元', '一万元至十万元', '十万元以上'); 

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('11', '9', '行为人存在以下哪种情形？', '4',
'曾因敲诈勒索受过刑事或行政处罚',
'对特殊人群（如未成年人、残疾人、老年人）敲诈勒索',
'以严重威胁公共安全或人身权利的方式敲诈勒索',
'无以上情形');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('10', '绑架罪');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('1', '10', '你属于以下哪一方', '4', '行为人', '行为人家属', '被害人', '被害人家属'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '10', '该案件是否已经到了执行阶段', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '3', '10', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`, `optionD`) VALUES ( '4', '10', '行为人绑架被害人时处于以下哪个年龄段？', '4', '不满14周岁或75周岁及以上', '已满14周岁，不满16周岁', '已满16周岁，不满18周岁', '已满18周岁，不满75周岁'); 
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES ('5', '10', '实施该行为时，行为人的精神状态属于以下哪种？（需司法鉴定资质医院或司法鉴定机构认定，不能主观判断）', 
'4', 
'精神状态正常的人', 
'间歇性精神病人', 
'尚未完全丧失辨认或控制自己行为能力的精神病人',
'完全丧失辨认或控制自己行为能力的精神病人');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '6', '10', '行为人是否盲或聋或哑', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '7', '10', '行为人有以下哪种情形', '4', '患有严重疾病，生活不能自理', '是怀孕的妇女', '是正在哺乳自己孩子的妇女', '以上情形都没有'); 
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('8', '10', '行为人属于以下哪种情形？', '4', 
'以勒索财物为目的绑架被害人',
'以勒索财物为目的偷盗被害人方婴幼儿',
'被害人被绑架作为人质',
'不属于以上情形');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`)
VALUES 
('9', '10', '行为人存在以下哪种情形？', '3', 
'故意杀害了被害人',
'故意伤害被害人，导致被害人重伤、死亡',
'不存在以上情形');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('11', '故意伤害罪');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('1', '11', '你属于以下哪一方', '4', '行为人', '行为人家属', '被害人', '被害人家属'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '11', '该案件是否已经到了执行阶段', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '3', '11', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`, `optionD`) VALUES ( '4', '11', '行为人故意伤害被害人时处于以下哪个年龄段？', '4', '不满14周岁或75周岁及以上', '已满14周岁，不满16周岁', '已满16周岁，不满18周岁', '已满18周岁，不满75周岁'); 
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES ('5', '11', '实施该行为时，行为人的精神状态属于以下哪种？（需司法鉴定资质医院或司法鉴定机构认定，不能主观判断）', 
'4', 
'精神状态正常的人', 
'间歇性精神病人', 
'尚未完全丧失辨认或控制自己行为能力的精神病人',
'完全丧失辨认或控制自己行为能力的精神病人');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '6', '11', '行为人是否盲或聋或哑', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '7', '11', '行为人有以下哪种情形', '4', '患有严重疾病，生活不能自理', '是怀孕的妇女', '是正在哺乳自己孩子的妇女', '以上情形都没有'); 
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('8', '11', '被害人的伤情属于以下哪种？', '4', 
'轻微伤或不构成损伤', 
'轻伤', 
'重伤', 
'死亡');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('9', '11', '你因为以下何种原因造成被害人受伤？', '4', 
'被害人承诺', 
'防卫过当', 
'紧急避险或正当防卫', 
'上述情形都没有');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('12', '强奸罪');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('1', '12', '你属于以下哪一方', '4', '行为人', '行为人家属', '被害人', '被害人家属'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '12', '该案件是否已经到了执行阶段', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '3', '12', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES ('4', '12', '实施该行为时，行为人的精神状态属于以下哪种？（需司法鉴定资质医院或司法鉴定机构认定，不能主观判断）', 
'4', 
'精神状态正常的人', 
'间歇性精神病人', 
'尚未完全丧失辨认或控制自己行为能力的精神病人',
'完全丧失辨认或控制自己行为能力的精神病人');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '5', '12', '行为人是否盲或聋或哑', '2', '是', '否');


INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('6', '12', '行为人是否为了与被害人发生性行为而采取暴力、胁迫或其他手段？（“暴力”指对女性施以人身伤害或限制自由；“胁迫”指精神强制；“其他手段”如利用醉酒、睡眠等）', '2', '是', '否');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('7', '12', '行为人是否已经与被害人发生了性行为？', '2', '是', '否');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('8', '12', '发生性行为时，被害人处于以下哪个年龄段？', '4', 
'不满14周岁', 
'已满14周岁不满16周岁', 
'已满16周岁不满18周岁', 
'已满18周岁');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('9', '12', '行为人属于以下哪一身份？', '4', 
'对未成年被害人负有监护、收养、看护、教育、医疗等职责的人员', 
'与未成年被害人具有共同生活关系且事实上负有照顾、保护等职责的人员', 
'同时符合上述两种身份', 
'以上都不是');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('10', '12', '行为人对被害人实施强奸行为时处于以下哪个年龄段？', '4', 
'不满14周岁', 
'已满14周岁，不满18周岁', 
'已满18周岁，不满75周岁', 
'已满75周岁');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('11', '12', '你存在以下哪些情形？', '4', '实施严重摧残、控制或胁迫（如非法拘禁、使用毒品、精神控制等）', 
'多次或多人作案、情节特别恶劣（如轮奸、当众强奸、长期作案、多人受害）', 
'制作或传播影像资料、造成被害人怀孕、死亡或其他严重后果', 
'没有以上情形');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('13', '非法经营罪');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, 
 `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('1', '13', '行为人的行为涉及以下哪一情形？（1）', '4',
 '提供“网络水军”服务', 
 '特定时期哄抬物价、牟取暴利', 
 '非法经营香烟专卖品', 
 '不属于以上行为');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, 
 `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('2', '13', '行为人的行为涉及以下哪一情形？（2）', '4',
 '买卖外汇', 
 '经营证券、期货、保险及资金支付结算', 
 '出版、印刷、复制、发行出版物', 
 '不属于以上行为');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, 
 `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('3', '13', '行为人的行为涉及以下哪一情形？（3）', '4',
 '未经批准擅自发行、销售彩票', 
 '未经依法核准擅自发行基金份额募集基金', 
 '非法贩卖赌博机及其专用软件', 
 '不属于以上行为');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, 
 `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('4', '13', '行为人的行为涉及以下哪一情形？（4）', '4',
 '非法贩卖麻醉药品或精神药品', 
 '私设屠宰场', 
 '擅自经营国际电信业务或涉港澳台电信业务进行营利活动', 
 '不属于以上行为');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, 
 `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('5', '13', '行为人的行为涉及以下哪一情形？（5）', '4',
 '非法生产、销售无线电设备', 
 '从事其他非法经营活动', 
 '不清楚', 
 '不属于以上行为');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) 
VALUES 
('6', '13', '行为人属于以下哪一主体？', '2', '个人', '单位');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '7', '13', '该案件是否已经到了执行阶段', '2', '是', '否');

INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`, `optionD`) VALUES ( '8', '13', '行为人非法经营时处于以下哪个年龄段？', '4', '不满14周岁或75周岁及以上', '已满14周岁，不满16周岁', '已满16周岁，不满18周岁', '已满18周岁，不满75周岁'); 

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES ('9', '13', '实施该行为时，行为人的精神状态属于以下哪种？（需司法鉴定资质医院或司法鉴定机构认定，不能主观判断）', 
'4', 
'精神状态正常的人', 
'间歇性精神病人', 
'尚未完全丧失辨认或控制自己行为能力的精神病人',
'完全丧失辨认或控制自己行为能力的精神病人');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '10', '13', '行为人是否盲或聋或哑', '2', '是', '否');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, 
 `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('11', '13', '行为人非法经营数额为多少万元？', '4',
 '3万元以下', 
 '3万元以上，10万元以下', 
 '10万元以上，50万元以下', 
 '50万元以上');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, 
 `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('12', '13', '行为人违法所得数额为多少万元？', '4',
 '1万元以下', 
 '1万元以上，3万元以下', 
 '3万元以上，10万元以下', 
 '10万元以上');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('14', '寻衅滋事罪');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('1', '14', '该案件是否已经到了执行阶段？案件经由法院作出判决生效后，说明判决进入了执行阶段', '2', '是','否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '14', '行为人有没有被公安机关采取强制措施（强制措施一般包括：拘传、取保候审、监视居住、拘留、逮捕）', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`,`optionD`) VALUES ( '3', '14', '行为人实施寻衅滋事行为时处于以下哪个年龄段？（指行为人肆意挑衅，随意殴打他人、骚扰他人或任意损毁、占用公私财物）', '4', '不满16周岁', '已满16周岁，不满18周岁','已满18周岁，不满75周岁','75周岁及以上');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`,`optionD`) VALUES ( '4', '14', '实施该行为时，行为人的精神状态属于以下哪种情形？精神异常的，需要有精神疾病司法鉴定资质的医院的诊断认定或者经过司法鉴定机构进行精神状态鉴定才能确认，不能主观臆断', '4', '精神状态正常的人', '间歇性精神病人','尚未完全丧失辨认或控制自己行为能力的精神病人','完全丧失辨认或控制自己行为能力的精神病人');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`,`optionD`) VALUES ( '5', '14', '行为人存在以下哪些行为？', '4', '随意殴打他人', '追逐、拦截、辱骂、恐吓他人','硬拿硬要或随意损毁、占用公司财物','以上都没有');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '6', '14', '行为人是否纠集他人实施了三次以上的寻衅滋事行为？', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '7', '14', '是的话之前的寻衅滋事行为是否被处罚过？', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('15', '走私、贩卖、运输、制造毒品罪');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('1', '15', '行为人属于以下哪一主体？(如果是公司、企业、事业单位以及机关、团体等社会组织，为了给本单位牟取非法利益，或者为了维护本单位的局部利益，经单位集体研究或经单位负责人决定，而故意实施危害社会的行为、以及不履行法律义务过失实施的严重危害社会的行为的请选择单位)', '2', '个人','单位');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('2', '15', '行为人是否是国家工作人员？国家工作人员包括：1.国家机关中从事公务的人员；2.国有公司、企业、事业单位、人民团体中从事公务的人员；3.国家机关、国有公司、企业、事业单位委派到非国有公司、企业、事业单位、社会团体从事公务的人员；4.其他依照法律从事公务的人员', '2', '是','否');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('3', '15', '该案件是否已经到了执行阶段？案件经由法院作出判决生效后，说明判决进入了执行阶段', '2', '是','否');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, 
 `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('4', '15', '行为人实施了以下哪种行为？', '4',
 '走私毒品', 
 '贩卖毒品', 
 '运输毒品', 
 '制造毒品');
 
 INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`, `optionD`) VALUES ( '5', '15', '行为人实施以上行为时处于以下哪个年龄段？', '4', '不满14周岁或75周岁及以上', '已满14周岁，不满16周岁', '已满16周岁，不满18周岁', '已满18周岁，不满75周岁'); 

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`,`optionD`) VALUES ( '6', '15', '实施该行为时，行为人的精神状态属于以下哪种情形？精神异常的，需要有精神疾病司法鉴定资质的医院的诊断认定或者经过司法鉴定机构进行精神状态鉴定才能确认，不能主观臆断', '4', '精神状态正常的人', '间歇性精神病人','尚未完全丧失辨认或控制自己行为能力的精神病人','完全丧失辨认或控制自己行为能力的精神病人');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '7', '15', '行为人是否盲或聋或哑', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '8', '15', '行为人有以下哪种情形', '4', '患有严重疾病，生活不能自理', '是怀孕的妇女', '是正在哺乳自己孩子的妇女', '以上情形都没有'); 

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, 
 `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('9', '15', '涉案毒品为以下哪种？', '4',
 '海洛因、甲基苯丙胺（冰毒）、可卡因等高危毒品',
 '鸦片、吗啡、3,4-亚甲二氧基甲基苯丙胺（MDMA）等传统毒品',
 '芬太尼、甲卡西酮等新精神活性物质',
 '其他毒品或未知毒品');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, 
 `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('10', '15', '涉案毒品有多少克？', '4',
 '10克以下',
 '10克以上不满50克',
 '50克以上不满200克',
 '200克以上');

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('11', '15', '行为人具有以下哪种情形？', '4',
 '运输毒品集团的首要分子',
 '携带枪支、弹药或爆炸物用于掩护运输毒品',
 '以暴力抗拒执法并造成严重后果',
 '以上情形都没有');


INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('12', '15', '行为人具有以下哪种情形？', '4',
 '利用或教唆未成年人运输毒品',
 '曾因毒品类犯罪被判过刑',
 '受雇运输毒品',
 '以上情形都没有');
 
 INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('13', '15', '行为人具有以下哪些情形？', '4',
 '多次运输毒品（三次及以上）',
 '组织、利用残疾人、重病者、孕妇或哺乳期妇女运输毒品',
 '存在其他情节严重的行为',
 '以上情形都没有');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('16', '运送他人偷越国（边）境罪');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`) VALUES ( '1', '16', '涉嫌运送他人出入国（边）境的行为人属于以下哪种身份？', '3', '具有中国国籍的内地人士', '具有中国国籍的港澳台人士','外籍人士（指不具有中国国籍的人）');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`,`optionD`) VALUES ( '2', '16', '被运送出入国（边）境的人员存在以下哪种情形？（出入境证件指的是中华人民共和国普通护照、往来港澳通行证、往来台湾通行证）', '4', '没有出入境证件', '逃避接受边防检查','使用伪造、变造、无效的出入境证件','以上都不存在');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`,`optionD`) VALUES ( '3', '16', '行为人实施了以下哪种行为？', '4', '采用步行的方式陪伴被运送人', '明知是偷越国（边）境人员，分段运送其前往国（边）境','在偷越国（边）境人员出境前或入境后，提供接驳、容留、藏匿等帮助','以上都不是');

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('4', '16', '行为人在运送他人偷越国（边）境中具有以下哪种情形？', '4',
 '多次实施运送行为',
 '运送10人以上偷越国（边）境',
 '通过运送他人偷越国（边）境获利20万元以上',
 '以上都没有');


INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('5', '16', '行为人在运送过程中是否造成严重后果？', '4',
 '过失致运送人重伤或死亡',
 '故意杀害、伤害运送人',
 '故意杀害、伤害边防检查人员',
 '以上都没有');

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('6', '16', '行为人是否有以下严重违法行为？', '4',
 '以暴力、威胁方法抗拒检查',
 '实施跨境赌博犯罪',
 '故意强奸或拐卖被运送人',
 '以上都没有');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ('7', '16', '该案件是否已经到了执行阶段？案件经由法院作出判决生效后，说明判决进入了执行阶段', '2', '是','否');
INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('8', '16', '行为人偷越国（边）境时处于以下哪个年龄段？', '4',
 '不满16周岁', 
 '已满16周岁，不满18周岁',
 '已满18周岁，不满75周岁',
 '75周岁及以上');

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('9', '16', '实施该行为时，行为人的精神状态属于以下哪种情形？精神异常的，需要有精神疾病司法鉴定资质的医院的诊断认定或者经过司法鉴定机构进行精神状态鉴定才能确认，不能主观臆断', '4',
 '精神状态正常的人', 
 '间歇性精神病人',
 '尚未完全丧失辨认或控制自己行为能力的精神病人',
 '完全丧失辨认或控制自己行为能力的精神病人');


INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`) 
VALUES 
('10', '16', '事发时，行为人是否能够辨认或者控制自己的行为？', '3', 
 '能', '不能','不清楚');


INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '11', '16', '行为人是否盲或聋或哑', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) 
VALUES ('17', '偷越国（边）境罪');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`) 
VALUES 
('1', '17', '涉嫌运送他人出入国（边）境的行为人属于以下哪种身份？', '3', 
 '具有中国国籍的内地人士', 
 '具有中国国籍的港澳台人士',
 '外籍人士（指不具有中国国籍的人）');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('2', '17', '行为人存在以下哪种行为？（出入境证件指的是中华人民共和国普通护照、往来港澳通行证、往来台湾通行证）', '4', 
 '没有出入境证件的情况下出入国（边）境或者逃避接受边防检查', 
 '采用其它方式非法出入国（边）境',
 '使用伪造、变造、无效的出入境证件',
 '以上都不存在'),
INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('3', '17', '行为人存在以下哪种行为？', '4',
 '偷越国（边）境三次以上或者三人以上结伙偷越国（边）境',
 '因偷越国（边）境被行政处罚后一年内又偷越国（边）境',
 '拉拢、引诱他人一起偷越国（边）境',
 '勾结境外组织、人员偷越国（边）境');

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`)
VALUES 
('4', '17', '该案件是否已经到了执行阶段？案件经由法院作出判决生效后，说明判决进入了执行阶段', '2',
 '是', '否');

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`)
VALUES 
('5', '17', '行为人有没有被公安机关采取强制措施？强制措施一般包括：拘传、取保候审、监视居住、拘留、逮捕', '2',
 '有', '没有');

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('6', '17', '行为人偷越国（边）境时处于以下哪个年龄段？', '4',
 '不满16周岁',
 '已满16周岁，不满18周岁',
 '已满18周岁，不满75周岁',
 '75周岁及以上');

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('7', '17', '实施该行为时，行为人的精神状态属于以下哪种情形？精神异常的，需要有精神疾病司法鉴定资质的医院的诊断认定或者经过司法鉴定机构进行精神状态鉴定才能确认，不能主观臆断', '4',
 '精神状态正常的人',
 '间歇性精神病人',
 '尚未完全丧失辨认或控制自己行为能力的精神病人',
 '完全丧失辨认或控制自己行为能力的精神病人');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`) 
VALUES 
('8', '17', '事发时，行为人是否能够辨认或者控制自己的行为？', '3', 
 '能', '不能','不清楚');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '9', '17', '行为人是否盲或聋或哑', '2', '是', '否');

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('10', '17', '行为人在偷越国（边）境的过程中存在以下哪种情形？', '4',
 '以走私、贩毒等犯罪为目的偷越国（边）境',
 '实施妨害公务、袭警、妨害传染病防治等行为',
 '实施跨境赌博犯罪',
 '上述情形都没有');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('18', '抢夺罪');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ('1', '18', '你属于以下哪一方', '4', '行为人', '行为人家属', '被害人', '被害人家属'); 
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '2', '18', '该案件是否已经到了执行阶段', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '3', '18', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`, `optionD`) VALUES ( '4', '18', '行为人抢劫时处于以下哪个年龄段？', '4', '不满14周岁或75周岁及以上', '已满14周岁，不满16周岁', '已满16周岁，不满18周岁', '已满18周岁，不满75周岁'); 
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES ('5', '18', '实施该行为时，行为人的精神状态属于以下哪种？（需司法鉴定资质医院或司法鉴定机构认定，不能主观判断）', 
'4', 
'精神状态正常的人', 
'间歇性精神病人', 
'尚未完全丧失辨认或控制自己行为能力的精神病人',
'完全丧失辨认或控制自己行为能力的精神病人');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '6', '18', '行为人是否患有严重生活疾病，生活不能自理', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`)
VALUES 
('7', '18', '行为人是否驾驶车辆夺取他人财物？', '2',
'是',
'否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '8', '18', '是否取得了财物', '2', '是', '否');  
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) VALUES ( '9', '18', '行为人取得的财物价值为多少', '4', '三千元以下', '三千元至一万元', '一万元至十万元', '十万元以上'); 

INSERT INTO `sportssite`.`suggest_question`
(`questionid`, `typeid`, `question`, `num_of_option`,
 `optionA`, `optionB`, `optionC`, `optionD`)
VALUES 
('10', '18', '行为人具有以下哪种情形？', '4',
 '因被害人不放手而强行夺取财物',
 '驾驶车辆逼挤、撞击或强行逼倒他人夺取财物',
 '明知可能致伤仍强行夺取并致人轻伤及以上（以鉴定报告为准）',
 '不存在以上情形');
INSERT INTO `sportssite`.`suggest_report_type` (`typeid`, `description`) VALUES ('19', '聚众斗殴罪');
INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('1', '19', '在聚众斗殴事件中行为人属于以下什么身份?', '4',
'首要分子',
'在聚众斗殴事件中起组织、策划、指挥作用的犯罪分子',
'积极参与者',
'除首要分子以外，在聚众斗殴中发挥主要作用，参与愿望强烈，主观恶性大，旨在积极推动斗殴事态发展或者在斗殴中直接致伤、致死他人者');

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('2', '19', '行为人存在以下哪种情形？', '4',
'多次聚众斗殴或在公共场所或交通要道聚众斗殴，造成社会秩序严重混乱',
'聚众斗殴人数多，规模大，社会影响恶劣',
'持械聚众斗殴',
'上述情形都没有');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '3', '19', '该案件是否已经到了执行阶段', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '4', '19', '行为人有没有被公安机关采取强制措施', '2', '有', '没有'); 

INSERT INTO `sportssite`.`suggest_question` ( `questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`,`optionC`, `optionD`) VALUES ( '5', '19', '行为人聚众斗殴时处于以下哪个年龄段？', '4', '不满14周岁或75周岁及以上', '已满14周岁，不满16周岁', '已满16周岁，不满18周岁', '已满18周岁，不满75周岁'); 

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES ('6', '19', '实施该行为时，行为人的精神状态属于以下哪种？（需司法鉴定资质医院或司法鉴定机构认定，不能主观判断）', 
'4', 
'精神状态正常的人', 
'间歇性精神病人', 
'尚未完全丧失辨认或控制自己行为能力的精神病人',
'完全丧失辨认或控制自己行为能力的精神病人');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '7', '19', '行为人是否盲或聋或哑', '2', '是', '否');
INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '8', '19', '
在聚众斗殴事件中是否发生了肢体冲突？', '2', '是', '否'); 

INSERT INTO `sportssite`.`suggest_question` 
(`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`, `optionC`, `optionD`) 
VALUES 
('9', '19', '对方的伤情属于以下哪种？', '4', 
'轻微伤或不构成损伤', 
'轻伤', 
'重伤', 
'死亡');

INSERT INTO `sportssite`.`suggest_question` (`questionid`, `typeid`, `question`, `num_of_option`, `optionA`, `optionB`) VALUES ( '10', '19', '
对方受伤是行为人直接造成的吗？', '2', '是', '否'); 
```



### 文件目录说明

```
filetree
|   .env
|   .gitignore
|   .gitlab-ci.yml
|   docker-compose.yml
|   Dockerfile
|   README.md
|   requirements.txt
|
+---app
|   |   main.py
|   |   __init__.py
|   |
|   +---api
│   │   │  chats.py
│   │   │  knowledge.py
│   │   │  login.py
│   │   │  reminder.py
│   │   │  suggestReport.py
│   │   │  upload.py
│   │   │  __init__.py
|   |
|   +---core
│   │   │  CustomResponse.py
│   │   │  paser_law.py
│   │   │  Question.py
│   │   │  rag.py
│   │   │  rat.py
│   │   │  Reminder.py
│   │   │  reminder_generate.py
│   │   │  rerank.py
│   │   │  security.py
│   │   │  show_dir.py
│   │   │  suggestReport.py
│   │   │  Task.py
│   │   │  __init__.py
|   |
|   +---db
│   │   │  chat_crud.py
│   │   │  knowledge_crud.py
│   │   │  reminder_crud.py
│   │   │  session.py
│   │   │  suggest_report_crud.py
│   │   │  template.py
│   │   │  user_crud.py
│   │   │  __init__.py
|   |   |
|   |
|   +---data
│   │   │  中华人民共和国刑法.md
│   │   │  
│   │   ├─cases
│   │   │      test.docx
│   │   │      严某危险驾驶罪刑事一审刑事判决书.docx
│   │   │      于某故意伤害罪刑事一审刑事判决书.docx
│   │   │      于某敲诈勒索罪减刑刑事裁定书.docx
│   │   │      ...
│   │   └─suggestReportTemplate
│   │          law_extra_1.md
│   │          law_extra_10.md
│   │          law_extra_11.md
│   │          ....
│   │  
|   +---models
│   │   │  ChatModel.py
│   │   │  KnowledgeDetailModel.py
│   │   │  KonwledgeModel.py
│   │   │  QAPairModel.py
│   │   │  ReminderChatModel.py
│   │   │  ReminderQAPairModel.py
│   │   │  ReminderTaskModel.py
│   │   │  ReportTypeModel.py
│   │   │  SuggestChatModel.py
│   │   │  SuggestQAPairModel.py
│   │   │  SuggestQuestionModel.py
│   │   │  SuggestReportModel.py
│   │   │  TemplateModel.py
│   │   │  UserModel.py
│   │   │  __init__.py
|   |
|   +---schemas
|   |   |   chat.py
|   |   |   token.py
|   |   |   user.py
|   |   |   __init__.py
|
\---tests
    |   test_user.py
    |   __init__.py
    |
    +---core
    |   |   test_rag.py
    |   |   test_rag_report.html
    |   |   test_security.py
    |   |   test_security_report.html
    |   |   __init__.py
    |   |
    |   +---assets
    |   |       style.css
    |
    +---db
    |   |   test_chat_crud.py
    |   |   test_chat_crud_report.html
    |   |   test_user_crud.py
    |   |   test_user_crud_report.html
    |   |   __init__.py
  

```
### 开发框架
本项目整体采用模块化分层结构，主要分为应用接口层（api）、核心逻辑层（core）、数据访问层（db）、数据模型层（models）、数据交换层（schemas）及测试模块（tests）。各层职责清晰，易于维护与扩展。关键运行入口为 app/main.py，容器化部署由 Dockerfile 和 docker-compose.yml 支持，依赖管理通过 requirements.txt 统一控制。
-  **应用接口层（api）**：该层主要负责对外提供API接口，处理所有用户请求和响应。每个文件实现一个功能模块的接口，确保前端与后端的通信。
- **核心逻辑层（core）**：核心逻辑层包含了应用的核心业务逻辑，主要负责实现应用的核心功能，如模型推理、安全认证等
- **数据访问层（db）**：数据访问层负责与数据库进行交互，执行增删改查（CRUD）操作，确保数据的存取操作与数据库结构的解
- **数据模型层（models）**：数据模型层定义了应用的数据结构和模型，采用 ORM（对象关系映射）技术将数据库表映射为 Python 类，确保数据和数据库之间的无缝对接
- **数据交换层（schemas）**：数据交换层负责定义输入输出的数据结构（Schema），主要利用 Pydantic 进行数据验证和序列化，确保前后端数据交换的正确性。
- **测试模块（tests）**：测试模块用于编写单元测试、集成测试等，确保各个模块的功能正确且符合预期，保障项目的稳定性。

### 部署

```
pip install -r requirements.txt
python -m app.main
```

### 使用到的框架

- [FastAPI](https://fastapi.tiangolo.com/)
- [Pytest](https://docs.pytest.org)
- [Qdrant]([Qdrant - Vector Database - Qdrant](https://qdrant.tech/))

### 版本控制

该项目使用Git进行版本管理。您可以在repository参看当前可用版本。



