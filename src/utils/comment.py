from typing import List, Optional
import requests


def publish_song_comment(
    session: requests.Session,
    logger,
    signer,
    resource_id: Optional[int] = None,
    content: str = "",
    thread_id: Optional[str] = None,
) -> bool:
    """调用网易 weapi 接口在歌曲评论区发布评论
    参数：
    - session: 复用的会话，需已携带 MUSIC_U/__csrf Cookie
    - logger: 日志实例，需实现 info/warning 方法
    - signer: 传入现有 Signer 实例，用于复用加密参数生成
    - resource_id: 歌曲的资源 ID（work.resourceId）
    - thread_id: 若有评论线程 ID（如 task.songCommentInfo.threadId），可传入覆盖
    - content: 评论文本
    返回：True 表示成功，False 表示失败或异常
    """
    try:
        if not content:
            return False

        csrf = str(session.cookies["__csrf"])  # 若缺失将抛异常，便于调用方定位
        if not thread_id:
            if not resource_id:
                return False
            thread_id = f"R_SO_4_{resource_id}"

        data = {
            "threadId": thread_id,
            "content": content,
            "csrf_token": csrf,
        }
        params = {
            "params": signer._get_params(data),
            "encSecKey": signer._get_enc_sec_key(),
        }

        resp = session.post(
            url=f"https://music.163.com/weapi/resource/comments/add?csrf_token={csrf}",
            data=params,
            headers={"Referer": "https://music.163.com/"},
            timeout=15,
        ).json()

        if resp.get("code") == 200:
            comment_id = (resp.get("comment") or {}).get("commentId") or resp.get("commentId")
            if comment_id:
                logger.info(f"评论发布成功，commentId={comment_id}")
            else:
                logger.info("评论发布成功")
            return True

        msg = resp.get("message") or resp.get("msg") or "未知错误"
        logger.warning(f"评论发布失败：{msg}")
        return False

    except Exception as e:
        logger.warning(f"发布评论时出现异常：{str(e)}")
        return False


def generate_comment(config, logger, work: dict) -> str:
    """根据配置生成一条中文短评
    - 受 enable_auto_comment 与 comment_min_length 影响
    - 仅生成文本，不在此处发布
    """
    try:
        if config.get("enable_auto_comment", True) is False:
            try:
                logger.info("自动评论已关闭，跳过生成评论")
            except Exception:
                pass
            return ""

        min_len = int(config.get("comment_min_length", 4))
        templates: List[str] = config.get("comment_templates") or [
            "旋律不错", "节奏顺滑", "氛围很棒", "人声清晰", "制作在线", "律动还行",
            "耐听一遍", "旋律抓耳", "情绪饱满", "细节到位", "副歌抓人", "编曲丰富",
            "声音通透", "氛围高级", "节奏带感", "质感在线", "层次清晰", "律动舒适",
            "听感自然", "表现稳定", "完成度高", "旋律舒服", "耐听耐品", "氛围治愈",
            "人声干净", "混音舒服", "动态自然", "细节丰富", "听感愉悦", "感染力强",
        ]

        import random

        comment = random.choice(templates)
        if len(comment) < min_len:
            extra = random.choice([t for t in templates if t != comment])
            delimiter = random.choice(["，", "、"])  # 中文逗号/顿号
            comment = f"{comment}{delimiter}{extra}"

        while len(comment) < min_len:
            comment += random.choice(["，", "、"]) + random.choice(templates)

        try:
            logger.debug(f"已生成评论文本，长度={len(comment)}")
        except Exception:
            pass
        return comment
    except Exception as e:
        try:
            logger.warning(f"生成评论时异常：{str(e)}，使用兜底短评")
        except Exception:
            pass
        return "旋律不错，听感自然"
