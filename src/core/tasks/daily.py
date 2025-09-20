from typing import Dict, Tuple

from ..signer import Signer
from .base import BaseTask
from src.utils.comment import publish_song_comment, generate_comment


class DailyTask(BaseTask):
    def __init__(self, session, logger, config):
        super().__init__(session, logger, config)
        self.api = {
            "task_data": "https://interface.music.163.com/api/music/partner/daily/task/get",
        }

    def execute(self) -> bool:
        try:
            complete, task_data = self._get_daily_tasks()
            if not complete:
                self._process_tasks(task_data)
            else:
                # 已完成也继续走发布评论逻辑（若配置开启）
                self._process_tasks(task_data)
            return True
        except Exception as e:
            self.logger.error(f"执行每日任务失败: {str(e)}")
            return False

    def _get_daily_tasks(self) -> Tuple[bool, Dict]:
        """获取每日任务"""
        response = self.session.get(
            url=self.api["task_data"],
            headers={"Referer": "https://mp.music.163.com/"},
            timeout=15,
        ).json()
        task_data = response.get("data", {})

        count = task_data.get("count", 0)
        completed_count = task_data.get("completedCount", 0)
        today_task = f"[{completed_count}/{count}]"
        complete = count == completed_count

        self.logger.info(f"今日任务：{'已完' if complete else '未完'}{today_task}")
        return complete, task_data

    def _process_tasks(self, task_data: Dict) -> None:
        """处理任务，并尝试在歌曲评论区发布短评（不影响评分主流程）"""
        self.logger.info("开始评分...")
        signer = Signer(self.session, task_data["id"], self.logger, self.config)

        for task in task_data.get("works", []):
            work = task["work"]
            if task.get("completed"):
                self.logger.info(f"{work['name']}「{work['authorName']}」已有评分：{int(task.get('score', 0))}分")
            else:
                signer.sign(work)

            # 评分完成（或已有评分）后，按需发布歌曲评论
            try:
                if self.config.get("enable_auto_comment", True):
                    comment_text = generate_comment(self.config, self.logger, work)
                    if comment_text:
                        thread_id = None
                        if task.get("songCommentInfo") and task["songCommentInfo"].get("threadId"):
                            thread_id = task["songCommentInfo"]["threadId"]
                        self.logger.info(
                            f"准备发布评论：len={len(comment_text)} threadId={thread_id or ('R_SO_4_' + str(work.get('resourceId')))}"
                        )
                        ok = publish_song_comment(
                            self.session,
                            self.logger,
                            signer,
                            work.get("resourceId"),
                            comment_text,
                            thread_id=thread_id,
                        )
                        if not ok:
                            self.logger.warning("评论发布未成功（见上方日志）")
            except Exception as e:
                # 记录告警但不中断主流程
                self.logger.warning(f"发布评论流程异常：{str(e)}")

